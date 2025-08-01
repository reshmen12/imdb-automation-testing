# IMDB Selenium Automation Test

This project automates testing on the IMDB website using Selenium WebDriver. The automation performs the following steps:

1. **Navigate to IMDB** - Opens the IMDB homepage
2. **Click Sign In** - Locates and clicks the sign-in button
3. **Create Account** - Navigates to account creation
4. **Auto-fill Form** - Automatically enters user data
5. **Show Alerts** - Displays JavaScript alerts for each step
6. **Logging** - Comprehensive logging of all actions

## Features

- ✅ **Automatic Value Entry** - Generates random user data automatically
- ✅ **Alert Messages** - Shows JavaScript alerts for each step
- ✅ **Comprehensive Logging** - Logs all actions to file and console
- ✅ **Error Handling** - Robust error handling and recovery
- ✅ **Configurable** - Easy to customize through config.py
- ✅ **Cross-platform** - Works on Windows, Mac, and Linux

## Prerequisites

- Python 3.7 or higher
- Chrome browser installed
- Internet connection

## Installation

1. **Clone or download** this project to your local machine

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Method 1: Run the test runner
```bash
python run_test.py
```

### Method 2: Run the main automation script
```bash
python imdb_automation.py
```

## Configuration

Edit `config.py` to customize:

- Browser settings (headless mode, window size)
- User data (random or predefined)
- Logging levels
- Timeouts and delays

## Project Structure

```
testing/
├── imdb_automation.py     # Main automation script
├── run_test.py           # Test runner script
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── README.md            # This file
└── imdb_automation.log  # Log file (created after running)
```

## What the Script Does

### 1. Setup Phase
- Configures logging to both file and console
- Sets up Chrome WebDriver with optimal settings
- Generates random user data for testing

### 2. Navigation Phase
- Opens IMDB homepage
- Waits for page to load completely
- Shows success alert

### 3. Sign In Phase
- Locates sign-in button using multiple selectors
- Clicks the sign-in button
- Shows success alert

### 4. Account Creation Phase
- Finds "Create Account" link
- Navigates to registration form
- Auto-fills form with generated data:
  - Random first name (e.g., "TestAbcdefgh")
  - Random email (e.g., "testabcdefgh@example.com")
  - Random password (e.g., "Test@abcdefgh123")

### 5. Logging and Alerts
- Logs every action with timestamp
- Shows JavaScript alerts for major steps
- Saves detailed logs to `imdb_automation.log`

## Sample Output

```
2024-07-03 10:30:15 - INFO - Chrome driver setup successfully
2024-07-03 10:30:16 - INFO - Navigating to IMDB homepage...
2024-07-03 10:30:18 - INFO - Successfully loaded IMDB homepage
2024-07-03 10:30:20 - INFO - Looking for sign in button...
2024-07-03 10:30:21 - INFO - Successfully clicked sign in button
2024-07-03 10:30:23 - INFO - Starting account creation process...
2024-07-03 10:30:25 - INFO - Generated user data: {'first_name': 'Testabcdefgh', 'email': 'testabcdefgh@example.com', 'password': 'Test@abcdefgh123'}
```

## Troubleshooting

### Common Issues

1. **ChromeDriver not found**
   - The script automatically downloads ChromeDriver
   - Ensure you have an internet connection

2. **Element not found**
   - IMDB may have updated their website structure
   - Check the log file for specific error details

3. **Timeout errors**
   - Increase timeout values in `config.py`
   - Check your internet connection speed

### Debug Mode

To run in debug mode with more detailed logging:
1. Edit `config.py`
2. Change `log_level` to `'DEBUG'`
3. Run the script again

## Notes

- The script is designed for educational and testing purposes
- Always respect website terms of service
- The script includes delays to avoid overwhelming the server
- Generated test data is random and not real user information

## Support

If you encounter any issues:
1. Check the log file `imdb_automation.log`
2. Ensure all dependencies are installed
3. Verify Chrome browser is installed and updated
4. Check your internet connection
