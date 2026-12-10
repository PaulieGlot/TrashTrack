# TrashTrack – End-User Guide

## 1. Introduction

TrashTrack is a mobile application designed to help users track how much trash they collect and where they collect it. The application uses GPS to record the locations of a user's cleanup walk and allows users to enter the weight of the trash they collect.

Users can create an account, log in, record cleanup walks, and view reports about their collected trash. The goal of TrashTrack is to make it easier to keep track of individual cleanup efforts and understand the impact they have on the environment.

## 2. Getting Started

### What You Need

Before using TrashTrack, make sure you have:

- A compatible Android device.
- An internet connection.
- GPS/location services enabled on your device.
- Location permissions enabled for TrashTrack.
- A TrashTrack account.

### Opening the Application

1. Open TrashTrack on your device.
2. Wait for the application to load.
3. Use the navigation bar to access the application's different sections.
4. If you do not have an account, open the Create Account screen to register.

The main screen is where users can begin tracking a cleanup walk. The navigation bar provides access to other sections of the application.

## 3. Creating an Account

New users must create an account before using features that require a personal login.

1. Open the Create Account screen.
2. Enter a username.
3. Enter a password.
4. Confirm the password if a confirmation field is provided.
5. Submit the registration form.
6. After successful registration, return to the Login screen and sign in.

**Important Account Requirements**

- Do not leave required fields blank.
- Usernames must meet the application's username requirements.
- Passwords must meet the application's password requirements.
- Make sure the password confirmation matches the password.

### Account Registration Validation
  
TrashTrack validates information entered into the registration form to help prevent incomplete or invalid account submissions.

- **Username:** A username is required and must not exceed 30 characters. Leading and trailing spaces are removed before submission.
- **Password:** A password is require and must contain between 8 and 128 characters.
- **Password Confirmation:** The confirmation password must match the original password exactly.
- **Missing Information:** If a required field is left blank, TrashTrack displays a message identifying the missing information.
- **Password Mismatch:** If the password and confirmation do not match, the application displays "Passwords do not match."
- **Duplicate Username:** If a username is already registered, the application is designed to display a message indicating that theusername is unavailable.

Users should correct any validation errors before submitting the registration form again. 

## 4. Logging In

To access your personal TrashTrack information:

1. Open the Login screen.
2. Enter your registered username.
3. Enter your password.
4. Select the Login button.
5. Once your credentials are accepted, you can access the application's main features.

If your login fails, check that your username and password are correct.

### Login Validation and Error Messages

TrashTrack provides feedback when users attempt to log in with incomplete or incorrect information.

- **Missing Username:** If the username field is blank, the application prompts the user to enter a username.
- **Missing Password:** If the password field is blank, the application prompts the user to enter a password.
- **Incorrect Credentials:** If the username or password is incorrect, the application displays an authentication error message.
- **Successful Login:** When valid credentials are accepted, the application grants access to the user's authenticated features.
- **Server Connection Issues:** If the authentication service is unavailable, users may need to check their internet connection and try again.

Users should verify their account credentialsand correct any displayed errors before attempting to log in again.

## 5. Tracking a Cleanup Walk

The walk tracking feature allows users to record where they collect trash using their device's GPS.

### Starting a Walk

1. Log in to your TrashTrack account.
2. Make sure location services are enabled.
3. Allow TrashTrack to access your device's location when prompted.
4. Open the Main screen.
5. Select the "Start Tracking!" button.
6. Begin your cleanup walk.

TrashTrack uses GPS coordinates to record your location as you move.

### Ending a Walk

1. Return to the Main screen when you finish collecting trash.
2. Select the "End Tracking" button, if displayed.
3. Enter the weight of the trash collected during the walk.
4. Submit or save the walk information.
5. Check your personal report to verify that the walk was recorded.

**Important:** Enter a valid positive weight. Do not leave the weight field blank or enter zero, a negative number, or non-numeric information.

## 6. Viewing Low-Level Reports

Low-level reports allow users to review information about their individual trash collection activity.

To view a report:

1. Log in to your account.
2. Open the Low-Level Reports section using the report option in the navigation bar.
3. View the information displayed in your personal report.
4. Check that your recorded walks and collected trash information appear correctly.

If you have not recorded any walks, your report may not have information to display yet.

## 7. Viewing High-Level Reports

The High-Level Reports section provides access to broader collection data and reporting features.

If the GeoJSON download feature is available:

1. Open the High-Level Reports section.
2. Select the GeoJSON download option.
3. Wait for the file to download.
4. Open the downloaded file using a compatible GeoJSON viewer.
5. Review the geographic information contained in the file.

GeoJSON files can be used to view geographic information, such as recorded cleanup locations, in compatible mapping applications.
If there are no recorded walks, the downloaded report may not contain any collection data.

## 8. Navigation

TrashTrack uses a navigation bar to move between the main application screens.

Navigation option and there purpose 

1. Account icon = Opens the account or login section. 
2. File-chart icon = Opens the Low-Level Reports section. 
3. Home icon = Returns to the Main screen. 
4. Chart-bar icon = Opens the High-Level Reports section. 
5. Exit icon = Opens the application's exit confirmation. 

The navigation bar helps users move between the application's main features without having to restart the application.

### Logout and Exit Functions

TrashTrack provides separate Logout and Exit functions to helps users manage their sessions and close their application.

**Logout:** The Logout function is accessed through the user account interface. When selected, it returns the user to the Login screen without closing TrashTrack. This behavior was confirmed during client-side testing.

**Exit:** The Exit function allows users to close TrashTRack. When an exit confirmation appears, users may confirm their decision or cancel to continue using the application.

The Logout function was moved from the navigation bar to avoid confusion between logging out and exiting the application.

## 9. Common Issues and Frequently Asked Questions

**Q: Why is TrashTrack not recording my location?**
**A: Check that GPS/location services are enabled on your device. Make sure you have granted TrashTrack permission to access your location. Try moving to an area with a better GPS signal.

**Q: Why can't I log in?**
**A: Verify that your username and password are correct. If you recently created an account, make sure registration was successful.

**Q: Why is my report empty?**
**A: Your report may be empty if you have not completed and saved a cleanup walk. Make sure you are logged in to the correct account.

**Q: Why are my reports or downloads not loading?**
**A: The application may be unable to communicate with the server. Check your internet connection and try again when the server is available.

**Q: Can I view a report without recording a walk?**
**A: You may open the report section, but there may be no personal collection information to display until you complete and save a walk.

**Q: What should I do if the application stops responding?**
**A: Close and reopen the application. Check your internet connection and GPS settings. If the problem continues, report the issue to the development team.

### Additional Account Management FAQs

**Q: Why can't I create an account?**

A: Verify that you entered a username and password that meet TrashTrack's requirements. Passwords must contain between 8 and 128 characters, and usernames cannot exceed 30 characters. Make sure both password fields match before submitting the form.

**Q: Why does TrashTrack say my passwords do not match?**

A: The password and confirmation password must be identical. Reenter both passwords carefully and submit the form again.

**Q: What happens when I log out?**

A: TrashTrack returns to the Login screen without closing the application. You can log in again using your registered credentials.

**Q: What should I do if the Create Account screen does not open?**

A: Close and restart the application. If the problem continues, report the issue to the development team and include any error messages displayed.

## 10. Tips for Using TrashTrack

- Make sure you are logged in before starting a cleanup walk.
- Enable GPS and location permissions before tracking.
- Keep your device with you while collecting trash.
- End your walk when you finish collecting.
- Enter the correct weight of the trash collected.
- Check your reports after saving a walk.
- Make sure you have an internet connection when submitting information or downloading reports.

## 11. Support and Troubleshooting

If you experience a problem that cannot be resolved using this guide, record what happened and when it occurred. Include the screen you were using and any error message displayed.

Share this information with the TrashTrack development team so the issue can be investigated and corrected.
