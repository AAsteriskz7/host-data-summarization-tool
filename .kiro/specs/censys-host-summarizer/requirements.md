# Requirements Document

## Introduction

This project involves developing a full-stack application that leverages AI to summarize Censys host data for cybersecurity analysis. The application will provide a user-friendly interface for selecting IP addresses and viewing AI-generated summaries of host information, including security-relevant details like services, vulnerabilities, and threat intelligence. The system must be completed within approximately 4 hours and demonstrate integration between frontend, backend, and AI components.

## Requirements

### Requirement 1

**User Story:** As a cybersecurity analyst, I want to select an IP address from a dropdown list, so that I can view detailed host information and an AI-generated summary.

#### Acceptance Criteria

1. WHEN the application loads THEN the system SHALL populate a dropdown with all available IP addresses from the hosts_dataset.json file
2. WHEN a user selects an IP address from the dropdown THEN the system SHALL display the raw JSON data for that host in a dedicated area
3. WHEN a user clicks the "Generate Summary" button THEN the system SHALL call the backend API and display the AI-generated summary
4. IF no IP address is selected THEN the system SHALL disable the summary generation button

### Requirement 2

**User Story:** As a cybersecurity analyst, I want the backend to process host data through an AI model, so that I can receive professional cybersecurity summaries.

#### Acceptance Criteria

1. WHEN the backend receives a request to `/summarize/<ip_address>` THEN the system SHALL extract the host data for that IP from the dataset
2. WHEN host data is found THEN the system SHALL format key information including IP, location, services, software, and vulnerabilities into a structured prompt
3. WHEN the prompt is ready THEN the system SHALL send it to Google's Gemini API for summarization
4. WHEN the AI response is received THEN the system SHALL return the summary as a JSON response
5. IF the IP address is not found in the dataset THEN the system SHALL return an appropriate error message

### Requirement 3

**User Story:** As a cybersecurity analyst, I want the AI to act as a professional cybersecurity expert, so that I receive accurate and relevant security assessments.

#### Acceptance Criteria

1. WHEN creating the AI prompt THEN the system SHALL instruct the LLM to act as a cybersecurity analyst
2. WHEN formatting the prompt THEN the system SHALL include structured data about services (port, protocol), software versions, and detected vulnerabilities
3. WHEN requesting the summary THEN the system SHALL ask for a concise, professional analysis highlighting critical security information
4. WHEN the AI generates content THEN the response SHALL focus on security implications and threat assessment

### Requirement 4

**User Story:** As a developer, I want the application to be easily deployable and configurable, so that it can be set up quickly on different environments.

#### Acceptance Criteria

1. WHEN setting up the application THEN the system SHALL read the Gemini API key from the GEMINI_API_KEY environment variable
2. WHEN the application starts THEN the system SHALL load and parse the hosts_dataset.json file successfully
3. WHEN deploying THEN the system SHALL provide clear setup instructions in the README.md file
4. IF the API key is missing THEN the system SHALL provide a clear error message indicating the missing configuration

### Requirement 5

**User Story:** As a developer, I want comprehensive documentation and testing instructions, so that I can understand, deploy, and verify the application functionality.

#### Acceptance Criteria

1. WHEN reviewing the project THEN the system SHALL include a detailed README.md with setup instructions for Windows
2. WHEN testing the application THEN the documentation SHALL provide manual testing steps
3. WHEN examining the codebase THEN the README SHALL describe the implemented AI techniques
4. WHEN considering improvements THEN the documentation SHALL include a "Future Enhancements" section with potential upgrades

### Requirement 6

**User Story:** As a user, I want a responsive and intuitive interface, so that I can efficiently navigate between host selection, data viewing, and summary generation.

#### Acceptance Criteria

1. WHEN using the interface THEN the system SHALL provide separate, clearly labeled areas for IP selection, raw data display, and summary display
2. WHEN data is loading THEN the system SHALL provide appropriate feedback to the user
3. WHEN errors occur THEN the system SHALL display user-friendly error messages
4. WHEN the summary is generated THEN the system SHALL clearly distinguish it from the raw data display