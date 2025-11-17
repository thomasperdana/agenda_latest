# Weekly Prayer Breakfast Agenda Processor

An automated system for generating weekly Saturday Prayer Breakfast agendas for the North Seminole County Gideons. This application processes church-related files, fetches KJV Bible verses, converts markdown to DOCX format, manages prayer card rotations, and sends email notifications.

## 📋 Overview

This Python application runs automatically every Monday at 2:00 PM EST to generate the agenda for the upcoming Saturday Prayer Breakfast. It intelligently rotates through various prayer elements, fetches scripture verses, and distributes the completed agenda to team members.

## ✨ Features

### Core Functionality
- **Automated Date Calculation**: Automatically determines last Saturday and next Saturday dates
- **Bible Verse Fetching**: Retrieves KJV Bible verses from bible-api.com for all scripture references
- **Markdown to DOCX Conversion**: Converts generated markdown agendas to Microsoft Word format using Pandoc
- **PDF Generation**: Creates PDF versions of agendas for archival purposes
- **Email Notifications**: Sends completed agendas to team members via Gmail SMTP
- **Comprehensive Logging**: Maintains detailed logs of all operations with email summaries

### Intelligent Rotation Management
- **Bible Reading Rotation**: Cycles through daily Bible readings from `hq2.md` based on the date
- **Prayer Card Rotation**: Automatically advances through prayer card pages (4-68)
- **International Reading**: Selects appropriate international prayer focus from `hq1.md`
- **State Reading**: Rotates through Florida-specific prayer items from `fl.md`
- **Widow Prayer**: Cycles through widow prayer list from `widow.md`
- **Pastor Prayer**: Rotates through local pastors from `pastor.md`

## 📁 Folder Structure

```
agenda_latest/
├── process_agenda.py          # Main application script
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── .gitignore                # Git ignore rules
├── input/                    # Source markdown files
│   ├── hq1.md               # International reading schedule
│   ├── hq2.md               # Bible reading rotation schedule
│   ├── pastor.md            # Local pastor rotation list
│   ├── fl.md                # Florida state reading schedule
│   ├── widow.md             # Widow prayer list
│   ├── prayer.md            # Prayer card content (pages 4-68)
│   └── [date] Saturday Prayer Breakfast Agenda.md  # Previous week's agenda
├── output/                   # Generated agenda files
│   ├── [date] Saturday Prayer Breakfast Agenda.md
│   ├── [date] Saturday Prayer Breakfast Agenda.docx
│   └── [date] Saturday Prayer Breakfast Agenda.pdf
├── temp/                     # Temporary files during processing
├── logs/                     # Application logs
│   └── agenda_processor_[timestamp].log
```

## 🚀 Setup Instructions

### Prerequisites

1. **Python 3.8 or higher**
   ```bash
   python3 --version
   ```

2. **Pandoc** (for document conversion)
   ```bash
   # Ubuntu/Debian
   sudo apt-get install pandoc texlive-xetex
   
   # macOS
   brew install pandoc basictex
   
   # Windows
   # Download from https://pandoc.org/installing.html
   ```

3. **Gmail App Password**
   - Enable 2-factor authentication on your Gmail account
   - Generate an app-specific password at https://myaccount.google.com/apppasswords
   - Update the `GMAIL_APP_PASSWORD` variable in `process_agenda.py`

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/thomasperdana/agenda_latest.git
   cd agenda_latest
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure email settings**
   
   Edit `process_agenda.py` and update the following variables:
   ```python
   GMAIL_USER = "your-email@gmail.com"
   GMAIL_APP_PASSWORD = "your-app-password"
   RECIPIENTS = ["recipient1@example.com", "recipient2@example.com"]
   LOG_RECIPIENT = "your-email@gmail.com"
   ```

4. **Update directory paths** (if not using default `/home/ubuntu/myapp`)
   
   Edit the `BASE_DIR` variable in `process_agenda.py`:
   ```python
   BASE_DIR = Path("/your/custom/path")
   ```

5. **Verify setup**
   ```bash
   python3 process_agenda.py
   ```

## 📖 Usage Instructions

### Manual Execution

Run the script manually at any time:
```bash
python3 process_agenda.py
```

The script will:
1. Calculate the dates for last Saturday and next Saturday
2. Read the previous week's agenda from the `input/` folder
3. Update all rotating elements (Bible readings, prayer cards, etc.)
4. Fetch KJV Bible verses for all scripture references
5. Generate markdown, DOCX, and PDF versions
6. Email the DOCX file to recipients
7. Copy the new agenda to `input/` for next week's processing
8. Send a log summary email

### Automated Execution

#### Linux/macOS (Cron)

1. Open crontab editor:
   ```bash
   crontab -e
   ```

2. Add the following line to run every Monday at 2:00 PM EST:
   ```bash
   0 14 * * 1 cd /home/ubuntu/myapp && /usr/bin/python3 process_agenda.py >> /home/ubuntu/myapp/logs/cron.log 2>&1
   ```

3. For EST timezone handling:
   ```bash
   0 14 * * 1 TZ=America/New_York cd /home/ubuntu/myapp && /usr/bin/python3 process_agenda.py >> /home/ubuntu/myapp/logs/cron.log 2>&1
   ```

#### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create a new task with the following settings:
   - **Trigger**: Weekly, every Monday at 2:00 PM
   - **Action**: Start a program
     - Program: `python.exe`
     - Arguments: `C:\path\to\process_agenda.py`
     - Start in: `C:\path\to\agenda_latest`

## 🔧 Configuration Files

### Input Files Description

- **hq1.md**: International reading schedule organized by day (1-31)
- **hq2.md**: Bible reading rotation schedule organized by month and day
- **pastor.md**: Table of local pastors and their churches for rotation
- **fl.md**: Florida state-specific prayer items organized by day
- **widow.md**: List of widows to pray for, organized by number
- **prayer.md**: Prayer card content organized by page number (4-68)
- **[date] Saturday Prayer Breakfast Agenda.md**: Previous week's agenda (template for next week)

### Email Configuration

The script sends two types of emails:

1. **Agenda Distribution** (to team members)
   - Subject: "Prayer Breakfast Agenda"
   - Attachment: DOCX file
   - Recipients: Configured in `RECIPIENTS` list

2. **Log Summary** (to administrator)
   - Subject: "Agenda Processor Log - SUCCESS/FAILED - [date]"
   - Attachment: Log file
   - Recipient: Configured in `LOG_RECIPIENT`

## 📅 Scheduled Execution Details

**Schedule**: Every Monday at 2:00 PM EST

**Why Monday?**
- Provides 5 days advance notice before Saturday
- Allows time for review and manual adjustments if needed
- Ensures the agenda is ready well before the weekend

**Process Flow**:
1. Monday 2:00 PM: Script executes automatically
2. Calculates dates (last Saturday → next Saturday)
3. Generates new agenda based on previous week's template
4. Sends DOCX to team members
5. Sends log summary to administrator
6. Prepares for next week's execution

## 🔍 Troubleshooting

### Common Issues

1. **"Last week's agenda file not found"**
   - Ensure the previous week's agenda exists in `input/` folder
   - Check the filename format: `YYYY-MM-DD Saturday Prayer Breakfast Agenda.md`

2. **"Error fetching KJV verse"**
   - Check internet connectivity
   - Verify bible-api.com is accessible
   - Review scripture reference format in the agenda

3. **"Pandoc conversion failed"**
   - Ensure Pandoc is installed: `pandoc --version`
   - For PDF conversion, ensure LaTeX is installed (texlive-xetex)

4. **"Error sending email"**
   - Verify Gmail app password is correct
   - Check that 2-factor authentication is enabled
   - Ensure SMTP settings are correct (smtp.gmail.com:587)

5. **"Permission denied" errors**
   - Check folder permissions: `chmod -R 755 /path/to/agenda_latest`
   - Ensure script is executable: `chmod +x process_agenda.py`

### Log Files

Check the logs for detailed error information:
```bash
tail -f logs/agenda_processor_*.log
```

## 🛠️ Dependencies

- **Python 3.8+**: Core runtime
- **requests**: HTTP library for API calls (Bible verses)
- **python-docx**: Microsoft Word document generation (optional, Pandoc is primary)
- **Pandoc**: Universal document converter (markdown → DOCX/PDF)
- **LaTeX (texlive-xetex)**: PDF generation engine

## 📧 Contact & Support

- **Administrator**: ThomasPerdana@gmail.com
- **Recipients**: 
  - gideon.northseminole@gmail.com
  - taewoo1@verizon.net

## 📝 License

This project is created for the North Seminole County Gideons organization.

## 🙏 Acknowledgments

- Bible verses provided by [bible-api.com](https://bible-api.com)
- Document conversion powered by [Pandoc](https://pandoc.org)
- Developed for the North Seminole County Gideons ministry

---

**Last Updated**: November 2025  
**Version**: 1.0  
**Maintained by**: Thomas Perdana
