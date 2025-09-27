# Email and Weather Automation Agent

A comprehensive AI agent that automates email processing and weather information retrieval with intelligent integration between the two services. The agent can monitor emails for weather-related keywords and automatically respond with current weather conditions and forecasts.

## 🌟 Features

### Email Automation
- **Send & Receive Emails**: Full SMTP/IMAP support for Gmail and other email providers
- **Automated Responses**: Intelligent keyword detection for weather requests
- **Location Extraction**: Smart parsing to identify locations from email content
- **HTML Templates**: Beautiful, responsive email templates for weather reports
- **Security**: XSS protection and safe email handling

### Weather Information Retrieval
- **Current Weather**: Real-time weather data from OpenWeatherMap API
- **5-Day Forecast**: Extended weather predictions
- **Extreme Weather Alerts**: Automatic detection and notification of dangerous conditions
- **Multiple Formats**: Support for city names, postal codes, and coordinates
- **User-Friendly Display**: Clean, readable weather information

### Intelligent Integration
- **Keyword Detection**: Automatically identifies weather-related email requests
- **Smart Location Parsing**: Extracts location information from natural language
- **Automated Replies**: Sends weather information without manual intervention
- **Error Handling**: Graceful handling of invalid locations and API failures
- **Logging**: Comprehensive logging for monitoring and debugging

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- OpenWeatherMap API key (free at [openweathermap.org](https://openweathermap.org/api))
- Email account with SMTP/IMAP access (Gmail recommended)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd Multitoolsapi-agent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up configuration**:
   ```bash
   cp config.env.example .env
   ```

4. **Configure your environment variables** in `.env`:
   ```env
   # Email Configuration
   EMAIL_ADDRESS=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
   
   # Weather API Configuration
   OPENWEATHER_API_KEY=your_openweather_api_key
   
   # Optional: Customize settings
   CHECK_INTERVAL_SECONDS=30
   WEATHER_KEYWORDS=weather,forecast,temperature
   AUTO_REPLY_ENABLED=true
   ```

### Gmail Setup

For Gmail users, you'll need to:

1. **Enable 2-Factor Authentication** on your Google account
2. **Generate an App Password**:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate a password for "Mail"
   - Use this password in your `.env` file

## 📖 Usage

### Command Line Interface

The agent provides a comprehensive CLI for different use cases:

#### 1. Monitor Emails (Main Feature)
Start monitoring your email for weather requests:
```bash
python main.py --monitor
```

The agent will:
- Check for new emails every 30 seconds (configurable)
- Detect emails containing weather keywords
- Extract location information
- Send automated weather responses

#### 2. Send Manual Weather Emails
Send weather information to specific recipients:
```bash
# Basic weather email
python main.py --send-weather --to user@example.com --location "New York"

# With 5-day forecast
python main.py --send-weather --to user@example.com --location "London, UK" --forecast
```

#### 3. Extreme Weather Alerts
Send alerts for dangerous weather conditions:
```bash
python main.py --extreme-alert --to user@example.com --location "Tokyo"
```

#### 4. Get Weather Information
Retrieve weather data and display in console:
```bash
# Current weather only
python main.py --get-weather --location "Paris"

# With forecast
python main.py --get-weather --location "Paris" --forecast
```

### Email Request Examples

Send emails to your configured address with these patterns:

```
Subject: Weather Request
Body: What's the weather like in New York?
```

```
Subject: Forecast
Body: Can you give me the weather forecast for London, UK?
```

```
Subject: Temperature Check
Body: What's the temperature in Tokyo today?
```

The agent will automatically:
1. Detect the weather-related keywords
2. Extract the location (New York, London UK, Tokyo)
3. Retrieve current weather and forecast
4. Send a formatted response

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `EMAIL_ADDRESS` | Your email address | - | ✅ |
| `EMAIL_PASSWORD` | Email password/app password | - | ✅ |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key | - | ✅ |
| `SMTP_SERVER` | SMTP server address | smtp.gmail.com | ❌ |
| `SMTP_PORT` | SMTP server port | 587 | ❌ |
| `IMAP_SERVER` | IMAP server address | imap.gmail.com | ❌ |
| `IMAP_PORT` | IMAP server port | 993 | ❌ |
| `CHECK_INTERVAL_SECONDS` | Email check interval | 30 | ❌ |
| `WEATHER_KEYWORDS` | Keywords to trigger weather responses | weather,forecast,temperature | ❌ |
| `AUTO_REPLY_ENABLED` | Enable automatic replies | true | ❌ |
| `LOG_LEVEL` | Logging level | INFO | ❌ |

### Weather Keywords

Customize which keywords trigger weather responses:
```env
WEATHER_KEYWORDS=weather,forecast,temperature,climate,rain,snow
```

### Supported Locations

The agent supports various location formats:
- **City names**: "New York", "London", "Tokyo"
- **City with country**: "London, UK", "Paris, France"
- **Postal codes**: "10001", "SW1A 1AA"
- **Coordinates**: "40.7128,-74.0060"

## 🛡️ Security Features

### Email Security
- **XSS Protection**: All email content is sanitized
- **Input Validation**: Location names and email addresses are validated
- **Secure Connections**: TLS/SSL encryption for all email communications
- **App Passwords**: Support for secure app-specific passwords

### API Security
- **Environment Variables**: Sensitive data stored in environment variables
- **Rate Limiting**: Built-in protection against API abuse
- **Error Handling**: Graceful handling of API failures without exposing sensitive data

## 📊 Logging and Monitoring

### Log Files
- **Location**: `logs/agent.log`
- **Format**: Timestamped entries with detailed information
- **Rotation**: Automatic log rotation (configurable)

### Log Levels
- **DEBUG**: Detailed debugging information
- **INFO**: General operational information
- **WARNING**: Non-critical issues
- **ERROR**: Error conditions

### Monitoring Commands
```bash
# View live logs
tail -f logs/agent.log

# Search for specific events
grep "weather request" logs/agent.log

# Monitor email processing
grep "Processing weather request" logs/agent.log
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Email Authentication Failed
```
Error: Failed to connect to SMTP server
```
**Solutions**:
- Verify your email credentials in `.env`
- For Gmail, ensure you're using an App Password, not your regular password
- Check if 2FA is enabled on your account

#### 2. Weather API Errors
```
Error: API request failed for weather data
```
**Solutions**:
- Verify your OpenWeatherMap API key
- Check if you've exceeded API rate limits
- Ensure the location name is valid

#### 3. No Weather Keywords Detected
```
No weather keywords found in email
```
**Solutions**:
- Check your `WEATHER_KEYWORDS` configuration
- Ensure keywords are lowercase and comma-separated
- Test with common keywords like "weather", "forecast"

### Debug Mode

Run with verbose logging for detailed debugging:
```bash
python main.py --monitor --verbose
```

### Testing Configuration

Test your setup without running the full agent:
```bash
# Test weather API
python main.py --get-weather --location "Test City"

# Test email sending
python main.py --send-weather --to your_email@example.com --location "Test City"
```

## 🚨 Fail-Safe Options

The system includes several fail-safe mechanisms to ensure reliability:

### 1. Connection Failures
- **Automatic Retry**: Failed connections are automatically retried
- **Graceful Degradation**: System continues operating even if some services fail
- **Error Notifications**: Failed operations are logged with detailed error messages

### 2. API Rate Limits
- **Built-in Delays**: Automatic delays between API requests
- **Error Recovery**: Graceful handling of rate limit errors
- **Alternative Responses**: Fallback messages when API is unavailable

### 3. Email Processing
- **Duplicate Prevention**: Tracks processed emails to avoid duplicates
- **Partial Failure Handling**: Continues processing even if individual emails fail
- **Connection Pooling**: Efficient connection management

### 4. Data Validation
- **Input Sanitization**: All user inputs are validated and sanitized
- **Location Validation**: Invalid locations are handled gracefully
- **Format Checking**: Email addresses and API responses are validated

## 🔄 Updates and Maintenance

### Keeping the System Updated

1. **Regular Updates**: Check for updates to dependencies
   ```bash
   pip install --upgrade -r requirements.txt
   ```

2. **API Key Rotation**: Regularly rotate your API keys for security

3. **Log Monitoring**: Regularly check logs for any issues

4. **Configuration Backup**: Keep backups of your `.env` configuration

### Performance Optimization

- **Adjust Check Interval**: Increase `CHECK_INTERVAL_SECONDS` for lower resource usage
- **Selective Monitoring**: Use specific folders instead of entire inbox
- **Caching**: Weather data is cached to reduce API calls

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines for:
- Code style and standards
- Testing requirements
- Documentation updates
- Feature requests

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the troubleshooting section above
- Review the logs for error details
- Open an issue on the project repository

---

**⚠️ Important Security Note**: Never commit your `.env` file or expose your API keys. Always use environment variables for sensitive configuration.
