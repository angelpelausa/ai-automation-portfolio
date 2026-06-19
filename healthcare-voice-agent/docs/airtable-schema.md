# Airtable Schema & Setup Guide
## Healthcare Voice Agent Database Configuration

This guide covers setting up Airtable as the central database for managing appointments and patient information.

---

## Table of Contents

1. [Base Creation](#base-creation)
2. [Table Schema](#table-schema)
3. [Field Definitions](#field-definitions)
4. [Access Control](#access-control)
5. [API Configuration](#api-configuration)
6. [Data Validation](#data-validation)
7. [Troubleshooting](#troubleshooting)

---

## Base Creation

### Step 1: Create New Base

1. Log in to Airtable (https://airtable.com)
2. Click "Create" in the top left
3. Select "Start from scratch"
4. Name the Base: **Dental Clinic Management**
5. Click "Create base"

### Step 2: Delete Default Table

1. Right-click the default "Table 1" at the bottom
2. Select "Delete table"
3. Confirm deletion

### Step 3: Create Appointments Table

1. Click the "+" button to add a new table
2. Name the table: **Appointments**
3. Click "Create table"

You now have a blank Appointments table. Proceed to configure the schema.

---

## Table Schema

### Fields Overview

The Appointments table contains the following fields:

| Field Name | Field Type | Required | Notes |
|-----------|-----------|----------|-------|
| Name | Single line text | Yes | Patient full name |
| Phone | Phone number | Yes | Contact number for confirmation |
| Service | Single select | Yes | Type of dental service |
| Date | Date | Yes | Appointment date |
| Time | Single line text | Yes | Appointment time (HH:MM format) |
| DateTime | Single line text | Yes | Full ISO 8601 timestamp |
| Status | Single select | Yes | Appointment status |
| CreatedAt | Created time | Auto | Automatic timestamp |
| Notes | Long text | No | Additional notes |

---

## Field Definitions

### 1. Name
**Type**: Single line text  
**Configuration**: 
- Field name: Name
- Description: Patient's full name as provided during booking

**Validation**: 
- Required field
- No special validation

**Example**: John Michael Doe

---

### 2. Phone
**Type**: Phone number  
**Configuration**:
- Field name: Phone
- Description: Contact number for appointment reminders

**Format**: 
- Accepts international format
- Store as: +63XXXXXXXXXX (Philippines)

**Example**: +639123456789

---

### 3. Service
**Type**: Single select  
**Configuration**:
- Field name: Service
- Description: Type of dental service requested

**Select Options**:
- General dental checkup
- Dental cleaning
- Fillings
- Tooth extraction
- Whitening

**Color coding** (optional):
- General dental checkup: Blue
- Dental cleaning: Green
- Fillings: Orange
- Tooth extraction: Red
- Whitening: Purple

**Example value**: Dental cleaning

---

### 4. Date
**Type**: Date  
**Configuration**:
- Field name: Date
- Description: Appointment date
- Date format: YYYY-MM-DD
- Include time: No

**Validation**: 
- Required field
- Cannot be in the past

**Example**: 2026-07-22

---

### 5. Time
**Type**: Single line text  
**Configuration**:
- Field name: Time
- Description: Appointment time in 24-hour format

**Format**: HH:MM (24-hour)

**Validation**: 
- Must be within operating hours (09:00 - 17:00)
- Monday to Friday only

**Example**: 14:30

---

### 6. DateTime
**Type**: Single line text  
**Configuration**:
- Field name: DateTime
- Description: Complete ISO 8601 timestamp for internal use

**Format**: YYYY-MM-DDTHH:MM:SS+08:00

**Timezone**: Asia/Manila (GMT+8)

**Validation**: 
- Combined from Date and Time fields
- Converted by Make.com automation

**Example**: 2026-07-22T14:30:00+08:00

---

### 7. Status
**Type**: Single select  
**Configuration**:
- Field name: Status
- Description: Current appointment status

**Select Options**:
- Booked (Default)
- Completed
- Cancelled
- No-show

**Color coding**:
- Booked: Green
- Completed: Blue
- Cancelled: Red
- No-show: Yellow

**Example value**: Booked

---

### 8. CreatedAt
**Type**: Created time  
**Configuration**:
- Field name: CreatedAt
- Description: Automatic timestamp when appointment was booked

**Format**: YYYY-MM-DD HH:MM:SS

**Timezone**: Auto-detected from account

**Example**: 2026-07-20 10:30:00

---

### 9. Notes
**Type**: Long text  
**Configuration**:
- Field name: Notes
- Description: Additional notes about the appointment (optional)

**Usage**: 
- Special requests (e.g., "patient requested morning appointment")
- Follow-up information
- Medical notes from receptionist

**Example**: "Patient mentioned crown work needed. Confirm materials with dentist."

---

## Creating the Fields

### Step-by-Step Field Creation

1. **Name field**
   - Click "+" in the table header
   - Name: Name
   - Type: Single line text
   - Save

2. **Phone field**
   - Click "+"
   - Name: Phone
   - Type: Phone number
   - Save

3. **Service field**
   - Click "+"
   - Name: Service
   - Type: Single select
   - Add options listed in Field Definitions section
   - Save

4. **Date field**
   - Click "+"
   - Name: Date
   - Type: Date
   - Format: YYYY-MM-DD
   - Save

5. **Time field**
   - Click "+"
   - Name: Time
   - Type: Single line text
   - Save

6. **DateTime field**
   - Click "+"
   - Name: DateTime
   - Type: Single line text
   - Save

7. **Status field**
   - Click "+"
   - Name: Status
   - Type: Single select
   - Add options: Booked, Completed, Cancelled, No-show
   - Set "Booked" as default
   - Save

8. **CreatedAt field**
   - Click "+"
   - Name: CreatedAt
   - Type: Created time
   - Save

9. **Notes field**
   - Click "+"
   - Name: Notes
   - Type: Long text
   - Save (optional field)

---

## Access Control

### Step 1: Generate Personal Access Token

1. Click your account icon (top right)
2. Select "Account settings"
3. Click "API" in the left sidebar
4. Under "Tokens", click "Create new token"
5. Configure the token:
   - **Token name**: HealthcareVoiceAgent
   - **Expiration**: 1 year (or your preference)
   - **Scopes** (required):
     - `data.records:read` - Read appointments
     - `data.records:write` - Create/update appointments
   - **Base access**: Select "Dental Clinic Management"
6. Click "Create token"
7. Copy the token and store securely (you won't see it again)

**IMPORTANT**: Never share this token publicly or commit it to version control.

### Step 2: Find Base ID

1. Go to the "Dental Clinic Management" base
2. Click the "Help" icon (?) in the top right
3. Select "API documentation"
4. Your Base ID is displayed (format: appXXXXXXXXXXXX)
5. Copy and save this ID

### Step 3: Configure Permissions in Make.com

When setting up Make.com automation, you'll use:
- Personal Access Token (from Step 1)
- Base ID (from Step 2)
- Table name: "Appointments"

---

## API Configuration

### Airtable API Endpoints

**Create Record**
```
POST https://api.airtable.com/v0/{baseId}/Appointments
Authorization: Bearer {accessToken}
Content-Type: application/json

{
  "records": [
    {
      "fields": {
        "Name": "John Doe",
        "Phone": "+639123456789",
        "Service": "Dental cleaning",
        "Date": "2026-07-22",
        "Time": "14:30",
        "DateTime": "2026-07-22T14:30:00+08:00",
        "Status": "Booked"
      }
    }
  ]
}
```

**Update Record**
```
PATCH https://api.airtable.com/v0/{baseId}/Appointments/{recordId}
Authorization: Bearer {accessToken}
Content-Type: application/json

{
  "records": [
    {
      "id": "{recordId}",
      "fields": {
        "Status": "Cancelled"
      }
    }
  ]
}
```

**Read Records**
```
GET https://api.airtable.com/v0/{baseId}/Appointments
Authorization: Bearer {accessToken}
```

---

## Data Validation

### Field Rules

**Name**
- Minimum length: 2 characters
- Maximum length: 100 characters
- Accepts: Letters, numbers, spaces, hyphens

**Phone**
- Format: Must be valid phone number
- Country: Philippines (+63)
- Minimum: 10 digits
- Maximum: 15 digits

**Service**
- Must be one of: General dental checkup, Dental cleaning, Fillings, Tooth extraction, Whitening
- Required field

**Date**
- Format: YYYY-MM-DD
- Cannot be in the past
- Must be Monday-Friday (no weekends)
- Operating hours: 9:00 AM - 5:00 PM

**Time**
- Format: HH:MM (24-hour)
- Valid range: 09:00 - 17:00
- 30-minute increments recommended

**DateTime**
- Format: ISO 8601 with timezone
- Timezone: Asia/Manila (GMT+8)
- Combined value of Date + Time fields

**Status**
- Must be one of: Booked, Completed, Cancelled, No-show
- Default: Booked

---

## Example Data

Here's what a sample appointment record looks like:

| Name | Phone | Service | Date | Time | DateTime | Status | CreatedAt | Notes |
|------|-------|---------|------|------|----------|--------|-----------|-------|
| Maria Santos | +639123456789 | Dental cleaning | 2026-07-22 | 14:30 | 2026-07-22T14:30:00+08:00 | Booked | 2026-07-20 10:15:00 | Patient requested afternoon slot |
| Juan Dela Cruz | +639987654321 | General dental checkup | 2026-07-23 | 09:00 | 2026-07-23T09:00:00+08:00 | Booked | 2026-07-20 11:30:00 | First-time patient |
| Angela Reyes | +639555123456 | Tooth extraction | 2026-07-24 | 15:00 | 2026-07-24T15:00:00+08:00 | Cancelled | 2026-07-18 14:20:00 | Patient rescheduled to 2026-08-05 |

---

## Troubleshooting

### Issue: Cannot create Personal Access Token

**Solution**:
1. Verify you have a Billing Account set up
2. Go to Account settings → Billing
3. If no billing account exists, create one
4. Try creating token again

### Issue: Token not working in Make.com

**Solution**:
1. Verify token has correct scopes selected
2. Verify Base access is set to "Dental Clinic Management"
3. Generate a new token if the old one is invalid
4. Check that Base ID is correct

### Issue: Records not appearing in Airtable

**Solution**:
1. Verify Make.com is sending data to correct Base ID
2. Check Make.com scenario execution logs
3. Verify field names match exactly (case-sensitive)
4. Check that all required fields are included in API call

### Issue: DateTime format incorrect

**Solution**:
1. Ensure ISO 8601 format is used: YYYY-MM-DDTHH:MM:SS+08:00
2. Verify timezone offset is +08:00 (Asia/Manila)
3. Date and Time fields must be converted by automation
4. Never pass natural language dates

### Issue: Status field not updating

**Solution**:
1. Verify Status field is Single select type
2. Check that new status value exists in field options
3. Verify Make.com has write permissions
4. Ensure PATCH request is using correct Record ID

---

## Best Practices

1. **Regular Backups**: Airtable automatically saves versions. Review them weekly.
2. **Field Organization**: Keep related fields together for better usability.
3. **Color Coding**: Use colors in Status and Service fields for quick visual reference.
4. **Naming Consistency**: Use consistent naming for patients and phone numbers.
5. **Archive Completed**: Move old completed appointments to an archive table after 6 months.
6. **Audit Trail**: CreatedAt field automatically logs when appointments are created.

---

## Next Steps

Once Airtable is configured:

1. Save your Personal Access Token securely
2. Note your Base ID
3. Proceed to `twilio-setup-guide.md` for the next setup step

---

**Last Updated**: June 2026
**Version**: 1.0
