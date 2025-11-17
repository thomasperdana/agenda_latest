#!/usr/bin/env python3
"""
Weekly Prayer Breakfast Agenda Processor
Runs every Monday at 2pm EST to generate next week's agenda
"""

import logging
import logging.handlers
import os
import sys
import re
import requests
import smtplib
import json
from datetime import datetime, timedelta
from pathlib import Path
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# Directory setup
BASE_DIR = Path("/home/ubuntu/myapp")
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"
LOG_DIR = BASE_DIR / "logs"

# Email configuration
GMAIL_USER = "ThomasPerdana@gmail.com"
GMAIL_APP_PASSWORD = "ktnd vioj bxxu aika"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
RECIPIENTS = ["gideon.northseminole@gmail.com", "taewoo1@verizon.net"]
LOG_RECIPIENT = "ThomasPerdana@gmail.com"

# Bible book names for regex matching
BIBLE_BOOK_NAMES = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth",
    "I Samuel", "II Samuel", "I Kings", "II Kings", "I Chronicles", "II Chronicles", "Ezra",
    "Nehemiah", "Esther", "Job", "Psalms", "Psalm", "Proverbs", "Ecclesiastes", "Song of Solomon",
    "Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
    "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah",
    "Malachi", "Matthew", "Matt", "Mark", "Luke", "John", "Acts", "Romans", "Rom",
    "I Corinthians", "I Cor", "II Corinthians", "II Cor", "Galatians", "Gal", "Ephesians", "Eph",
    "Philippians", "Phil", "Colossians", "Col", "I Thessalonians", "I Thess",
    "II Thessalonians", "II Thess", "I Timothy", "I Tim", "II Timothy", "II Tim",
    "Titus", "Philemon", "Hebrews", "Heb", "James", "I Peter", "I Pet", "II Peter", "II Pet",
    "I John", "II John", "III John", "Jude", "Revelation", "Rev"
]


def setup_logging():
    """Setup comprehensive logging system"""
    log_file = LOG_DIR / f"agenda_processor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger, log_file


def calculate_dates():
    """Calculate last Saturday and next Saturday from current date"""
    logger = logging.getLogger(__name__)
    today = datetime.now()
    
    # Find last Saturday (day 5 = Saturday, 0 = Monday)
    days_since_saturday = (today.weekday() + 2) % 7
    if days_since_saturday == 0:
        days_since_saturday = 7
    last_saturday = today - timedelta(days=days_since_saturday)
    
    # Next Saturday is 7 days after last Saturday
    next_saturday = last_saturday + timedelta(days=7)
    
    logger.info(f"Last Saturday: {last_saturday.strftime('%Y-%m-%d')}")
    logger.info(f"Next Saturday: {next_saturday.strftime('%Y-%m-%d')}")
    
    return last_saturday, next_saturday


def read_file(filepath):
    """Read file content"""
    logger = logging.getLogger(__name__)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        logger.info(f"Successfully read file: {filepath}")
        return content
    except Exception as e:
        logger.error(f"Error reading file {filepath}: {e}")
        return None


def write_file(filepath, content):
    """Write content to file"""
    logger = logging.getLogger(__name__)
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Successfully wrote file: {filepath}")
        return True
    except Exception as e:
        logger.error(f"Error writing file {filepath}: {e}")
        return False


def get_bible_reading_rotation(next_saturday):
    """Get Bible reading rotation from hq2.md based on next Saturday's date"""
    logger = logging.getLogger(__name__)
    hq2_content = read_file(INPUT_DIR / "hq2.md")
    if not hq2_content:
        return "James 4"  # Default fallback
    
    month = next_saturday.strftime("%B").upper()
    day = next_saturday.day
    
    # Find the month section
    month_pattern = rf"## \*\*{month}\*\*.*?\n(.*?)(?=\n## \*\*|$)"
    month_match = re.search(month_pattern, hq2_content, re.DOTALL)
    
    if month_match:
        month_section = month_match.group(1)
        # Find the day entry
        day_pattern = rf"\| {day} \| (.*?) \|"
        day_match = re.search(day_pattern, month_section)
        if day_match:
            reading = day_match.group(1).strip()
            logger.info(f"Found Bible reading for {month} {day}: {reading}")
            return reading
    
    logger.warning(f"Could not find Bible reading for {month} {day}, using default")
    return "James 4"


def get_prayer_card_page(current_page_text):
    """Increment prayer card page number"""
    logger = logging.getLogger(__name__)
    
    # Extract current page number
    page_match = re.search(r'Page (\d+)', current_page_text)
    if page_match:
        current_page = int(page_match.group(1))
        next_page = current_page + 1
        
        # Wrap around if needed (assuming pages go up to 68 based on prayer.md)
        if next_page > 68:
            next_page = 4  # Start over at page 4
        
        logger.info(f"Prayer card page: {current_page} -> {next_page}")
        return next_page
    
    return 40  # Default fallback


def get_international_reading(next_saturday):
    """Get international reading from hq1.md based on day number"""
    logger = logging.getLogger(__name__)
    hq1_content = read_file(INPUT_DIR / "hq1.md")
    if not hq1_content:
        return "Default international reading"
    
    day = next_saturday.day
    
    # Find the day section
    day_pattern = rf"## \*\*DAY {day}\*\*(.*?)(?=\n## \*\*DAY|$)"
    day_match = re.search(day_pattern, hq1_content, re.DOTALL)
    
    if day_match:
        reading = day_match.group(1).strip()
        logger.info(f"Found international reading for day {day}")
        return reading
    
    logger.warning(f"Could not find international reading for day {day}")
    return "Default international reading"


def get_state_reading(next_saturday):
    """Get state reading from fl.md based on day number"""
    logger = logging.getLogger(__name__)
    fl_content = read_file(INPUT_DIR / "fl.md")
    if not fl_content:
        return "Default state reading"
    
    day = next_saturday.day
    
    # Find the day section
    day_pattern = rf"## Day {day}[^\n]*\n(.*?)(?=\n## Day|$)"
    day_match = re.search(day_pattern, fl_content, re.DOTALL)
    
    if day_match:
        reading = day_match.group(1).strip()
        logger.info(f"Found state reading for day {day}")
        return reading
    
    logger.warning(f"Could not find state reading for day {day}")
    return "Default state reading"


def get_widow_prayer(next_saturday):
    """Get widow prayer from widow.md based on day number"""
    logger = logging.getLogger(__name__)
    widow_content = read_file(INPUT_DIR / "widow.md")
    if not widow_content:
        return "Default widow prayer"
    
    day = next_saturday.day
    
    # Find the day section
    day_pattern = rf"### {day}\. (.*?)(?=\n###|$)"
    day_match = re.search(day_pattern, widow_content, re.DOTALL)
    
    if day_match:
        reading = day_match.group(1).strip()
        logger.info(f"Found widow prayer for day {day}")
        return reading
    
    logger.warning(f"Could not find widow prayer for day {day}")
    return "Default widow prayer"


def get_next_pastor(current_pastor_text):
    """Get next pastor from pastor.md (rotate to next entry)"""
    logger = logging.getLogger(__name__)
    pastor_content = read_file(INPUT_DIR / "pastor.md")
    if not pastor_content:
        return "Default Pastor - Default Church"
    
    # Extract current pastor church name
    church_match = re.search(r'- (.+)$', current_pastor_text, re.MULTILINE)
    if not church_match:
        return "Default Pastor - Default Church"
    
    current_church = church_match.group(1).strip()
    
    # Parse pastor.md to find all entries
    pastor_lines = [line for line in pastor_content.split('\n') if line.strip().startswith('|') and not line.startswith('| #')]
    
    # Find current entry and get next one
    for i, line in enumerate(pastor_lines):
        if current_church in line:
            next_index = (i + 1) % len(pastor_lines)
            next_line = pastor_lines[next_index]
            
            # Parse the next line
            parts = [p.strip() for p in next_line.split('|') if p.strip()]
            if len(parts) >= 3:
                pastor_name = parts[1]
                church_name = parts[2]
                logger.info(f"Next pastor: {pastor_name} - {church_name}")
                return f"{church_name} - {pastor_name}"
    
    logger.warning("Could not find next pastor, using first entry")
    # Return first entry as fallback
    if pastor_lines:
        parts = [p.strip() for p in pastor_lines[0].split('|') if p.strip()]
        if len(parts) >= 3:
            return f"{parts[2]} - {parts[1]}"
    
    return "Default Pastor - Default Church"


def get_kjv_verse(reference):
    """Fetch KJV verses from bible-api.com"""
    logger = logging.getLogger(__name__)
    base_url = "https://bible-api.com/"
    
    # Clean up reference
    reference = reference.strip()
    encoded_reference = requests.utils.quote(reference)
    api_url = f"{base_url}{encoded_reference}?translation=kjv"
    
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        verses = []
        if 'verses' in data:
            for verse_data in data['verses']:
                verses.append({
                    "verse": verse_data.get("verse"),
                    "text": verse_data.get("text", "").strip()
                })
        elif 'text' in data:
            verses.append({
                "verse": data.get("verse_start") or data.get("verse"),
                "text": data['text'].strip()
            })
        
        logger.info(f"Fetched {len(verses)} verse(s) for '{reference}'")
        return verses
        
    except Exception as e:
        logger.error(f"Error fetching KJV verse for '{reference}': {e}")
        return []


def insert_bible_verses(content):
    """Insert KJV Bible verses for all scripture references"""
    logger = logging.getLogger(__name__)
    
    # Build regex pattern for Bible references
    book_pattern = '|'.join([re.escape(book) for book in BIBLE_BOOK_NAMES])
    # Match patterns like "John 3:16", "I John 2:15-17", "Romans 1:16"
    verse_pattern = rf'\b({book_pattern})\.?\s+(\d+):(\d+(?:-\d+)?(?:,\s*\d+(?:-\d+)?)*)\b'
    
    def replace_verse(match):
        full_ref = match.group(0)
        verses = get_kjv_verse(full_ref)
        
        if verses:
            verse_text = "\n\n**Scripture Text:**\n"
            for v in verses:
                verse_text += f"> {v['text']}\n"
            return full_ref + verse_text
        return full_ref
    
    updated_content = re.sub(verse_pattern, replace_verse, content, flags=re.IGNORECASE)
    logger.info("Completed Bible verse insertion")
    return updated_content


def process_agenda(last_saturday, next_saturday):
    """Main processing function to create next week's agenda"""
    logger = logging.getLogger(__name__)
    
    # Find last week's agenda file
    last_week_filename = f"{last_saturday.strftime('%Y-%m-%d')} Saturday Prayer Breakfast Agenda.md"
    last_week_file = INPUT_DIR / last_week_filename
    
    if not last_week_file.exists():
        logger.error(f"Last week's agenda file not found: {last_week_file}")
        return None
    
    # Read last week's agenda
    content = read_file(last_week_file)
    if not content:
        return None
    
    # Update title with next week's date
    next_week_date_str = next_saturday.strftime('%Y-%m-%d')
    content = re.sub(
        r'North Seminole County Gideons - \d{4}-\d{2}-\d{2}',
        f'North Seminole County Gideons - {next_week_date_str}',
        content
    )
    
    # Update Bible Reading Rotation
    bible_reading = get_bible_reading_rotation(next_saturday)
    content = re.sub(
        r'Bible Reading Rotation - [^\n]+',
        f'Bible Reading Rotation - {bible_reading}',
        content
    )
    
    # Update Prayer Card rotation
    prayer_card_match = re.search(r'Prayer Card Together - Page \d+', content)
    if prayer_card_match:
        current_page_text = prayer_card_match.group(0)
        next_page = get_prayer_card_page(current_page_text)
        
        # Get the prayer card content from prayer.md
        prayer_content = read_file(INPUT_DIR / "prayer.md")
        if prayer_content:
            page_pattern = rf"## Page {next_page}\n(.*?)(?=\n## Page|$)"
            page_match = re.search(page_pattern, prayer_content, re.DOTALL)
            if page_match:
                page_content = page_match.group(1).strip()
                # Extract the title and verse reference
                title_match = re.search(r'### (.+)', page_content)
                verse_match = re.search(r'\* {3}(.+)', page_content)
                if title_match and verse_match:
                    title = title_match.group(1).strip()
                    verse_ref = verse_match.group(1).strip()
                    content = re.sub(
                        r'Prayer Card Together - Page \d+ [^\n]+',
                        f'Prayer Card Together - Page {next_page} {title}: {verse_ref}',
                        content
                    )
    
    # Update International Reading
    international_reading = get_international_reading(next_saturday)
    content = re.sub(
        r'International Reading by TaeWoo Lee\n.*?(?=\n\nState Reading)',
        f'International Reading by TaeWoo Lee\n{international_reading}',
        content,
        flags=re.DOTALL
    )
    
    # Update State Reading
    state_reading = get_state_reading(next_saturday)
    content = re.sub(
        r'State Reading by Alvin Beverly\n.*?(?=\n---\n\n## Pray for special needs)',
        f'State Reading by Alvin Beverly\n{state_reading}',
        content,
        flags=re.DOTALL
    )
    
    # Update Widow Prayer
    widow_prayer = get_widow_prayer(next_saturday)
    content = re.sub(
        r'Pray for the Widows by Donald Tise - \d+\. [^\n]+\n[^\n]+',
        f'Pray for the Widows by Donald Tise - {next_saturday.day}. {widow_prayer}',
        content
    )
    
    # Update Pastor Prayer
    pastor_match = re.search(r'Pray for Local Pastor by Johnny Perry - (.+)', content)
    if pastor_match:
        current_pastor = pastor_match.group(1)
        next_pastor = get_next_pastor(current_pastor)
        content = re.sub(
            r'Pray for Local Pastor by Johnny Perry - .+',
            f'Pray for Local Pastor by Johnny Perry - {next_pastor}',
            content
        )
    
    # Insert Bible verses
    content = insert_bible_verses(content)
    
    # Save the updated agenda
    next_week_filename = f"{next_week_date_str} Saturday Prayer Breakfast Agenda.md"
    next_week_file = OUTPUT_DIR / next_week_filename
    
    if write_file(next_week_file, content):
        logger.info(f"Successfully created next week's agenda: {next_week_file}")
        return next_week_file
    
    return None


def convert_to_docx(md_file):
    """Convert markdown to DOCX using pandoc"""
    logger = logging.getLogger(__name__)
    
    docx_file = md_file.with_suffix('.docx')
    
    try:
        import subprocess
        result = subprocess.run(
            ['pandoc', str(md_file), '-o', str(docx_file)],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            logger.info(f"Successfully converted to DOCX: {docx_file}")
            return docx_file
        else:
            logger.error(f"Pandoc conversion failed: {result.stderr}")
            return None
            
    except Exception as e:
        logger.error(f"Error converting to DOCX: {e}")
        return None


def convert_to_pdf(input_file):
    """Convert file to PDF using pandoc"""
    logger = logging.getLogger(__name__)
    
    pdf_file = input_file.with_suffix('.pdf')
    
    try:
        import subprocess
        result = subprocess.run(
            ['pandoc', str(input_file), '-o', str(pdf_file), '--pdf-engine=xelatex'],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            logger.info(f"Successfully converted to PDF: {pdf_file}")
            return pdf_file
        else:
            logger.error(f"PDF conversion failed: {result.stderr}")
            return None
            
    except Exception as e:
        logger.error(f"Error converting to PDF: {e}")
        return None


def send_email(subject, body, attachments=None, recipients=None):
    """Send email via Gmail SMTP"""
    logger = logging.getLogger(__name__)
    
    if recipients is None:
        recipients = RECIPIENTS
    
    try:
        msg = MIMEMultipart()
        msg['From'] = GMAIL_USER
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach files
        if attachments:
            for filepath in attachments:
                if filepath and Path(filepath).exists():
                    with open(filepath, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename={Path(filepath).name}'
                        )
                        msg.attach(part)
        
        # Send email
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        logger.info(f"Email sent successfully to {recipients}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return False


def main():
    """Main execution function"""
    logger, log_file = setup_logging()
    logger.info("=" * 80)
    logger.info("Starting Weekly Prayer Breakfast Agenda Processor")
    logger.info("=" * 80)
    
    execution_log = []
    success = True
    
    try:
        # Calculate dates
        execution_log.append("Step 1: Calculate dates")
        last_saturday, next_saturday = calculate_dates()
        execution_log.append(f"  Last Saturday: {last_saturday.strftime('%Y-%m-%d')}")
        execution_log.append(f"  Next Saturday: {next_saturday.strftime('%Y-%m-%d')}")
        
        # Process agenda
        execution_log.append("\nStep 2: Process agenda")
        agenda_file = process_agenda(last_saturday, next_saturday)
        if not agenda_file:
            raise Exception("Failed to process agenda")
        execution_log.append(f"  Created: {agenda_file.name}")
        
        # Convert to DOCX
        execution_log.append("\nStep 3: Convert to DOCX")
        docx_file = convert_to_docx(agenda_file)
        if docx_file:
            execution_log.append(f"  Created: {docx_file.name}")
        else:
            execution_log.append("  Warning: DOCX conversion failed")
        
        # Convert to PDF
        execution_log.append("\nStep 4: Convert to PDF")
        pdf_md = convert_to_pdf(agenda_file)
        if pdf_md:
            execution_log.append(f"  Created: {pdf_md.name}")
        
        if docx_file:
            pdf_docx = convert_to_pdf(docx_file)
            if pdf_docx:
                execution_log.append(f"  Created: {pdf_docx.name}")
        
        # Send email with DOCX attachment
        execution_log.append("\nStep 5: Send email to recipients")
        email_body = f"""Dear Team,

Please find attached the Prayer Breakfast Agenda for {next_saturday.strftime('%A, %B %d, %Y')}.

This agenda was automatically generated on {datetime.now().strftime('%Y-%m-%d at %H:%M:%S EST')}.

Blessings,
Automated Agenda System
"""
        
        attachments = [docx_file] if docx_file else []
        if send_email("Prayer Breakfast Agenda", email_body, attachments):
            execution_log.append(f"  Email sent to: {', '.join(RECIPIENTS)}")
        else:
            execution_log.append("  Warning: Email sending failed")
            success = False
        
        # Copy next week's agenda back to input directory
        execution_log.append("\nStep 6: Copy agenda to input directory")
        import shutil
        shutil.copy2(agenda_file, INPUT_DIR / agenda_file.name)
        execution_log.append(f"  Copied to: {INPUT_DIR / agenda_file.name}")
        
        # Move generated files to temp directory
        execution_log.append("\nStep 7: Move files to temp directory")
        for file in [agenda_file, docx_file, pdf_md]:
            if file and file.exists():
                dest = TEMP_DIR / file.name
                shutil.move(str(file), str(dest))
                execution_log.append(f"  Moved: {file.name}")
        
        execution_log.append("\n" + "=" * 80)
        execution_log.append("EXECUTION COMPLETED SUCCESSFULLY")
        execution_log.append("=" * 80)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        execution_log.append(f"\nERROR: {str(e)}")
        success = False
    
    # Send log summary email
    log_summary = "\n".join(execution_log)
    log_subject = f"Agenda Processor Log - {'SUCCESS' if success else 'FAILED'} - {datetime.now().strftime('%Y-%m-%d')}"
    send_email(log_subject, log_summary, [log_file], [LOG_RECIPIENT])
    
    logger.info("Process completed")
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
