# TrashTrack Account Management — Technical Documentation

## Overview

The TrashTrack account-management system allows users to register accounts, log in, and log out of the application.

The client-side interface is developed using Python, Kivy, and KivyMD. Account-management functions communicate with the FastAPI backend to process registration and authentication requests.

## Related Application Files

- `client_side/main.py` — Contains the client-side login, registration, and navigation logic.
- `client_side/kv/user_login.kv` — Defines the login interface and validation feedback.
- `client_side/kv/create_account.kv` — Defines the account-registration interface.
- `client_side/kv/navbar.kv` — Defines application navigation controls.
- `server_side/main.py` — Contains the FastAPI application and API routes.
- `server_side/auth.py` — Contains backend authentication-related functionality.

## Account Registration

The account-registration interface collects a username, password, and password confirmation.

Client-side validation checks include:

- Required username and password fields.
- Username length restrictions.
- Password length requirements.
- Matching password and confirmation fields.

When validation fails, the application displays an appropriate error message.

When validation succeeds, the client submits the registration request to the backend `/users` endpoint.

The backend processes the request and is responsible for determining whether the account can be created.

## User Authentication

The login interface requires a username and password.

The client checks for missing information before submitting the login request.

Authentication requests are sent to the backend `/login` endpoint.

When authentication succeeds, the backend returns an access token used by the client for authenticated requests.

When authentication fails, the client displays an error message.

Authentication requests are processed using a background thread to help maintain responsiveness in the graphical interface.

## Logout Functionality

The application includes a separate Logout function.

The client-side implementation calls the application's token-clearing functionality and returns the user to the Login screen.

The Logout function was separated from the Exit control to distinguish ending a user session from closing the application.

## Testing and Debugging

During development, account-management testing included:

- Required-field validation.
- Password-length validation.
- Password-confirmation validation.
- Navigation to the Create Account screen.
- Navigation back to Login.
- Logout navigation without closing the application.

Two issues encountered during development were:

1. A Create Account navigation error caused by an incorrect or unavailable method reference.
2. An application startup error involving the `load_saved_token()` method.

Both issues were corrected in the development version tested.

Additional integration testing is necessary to verify behavior against the current backend and application version.

## Maintenance Considerations

Developers modifying account-management functionality should:

- Keep client-side input validation consistent with backend requirements.
- Verify that Kivy widget IDs match the methods referencing them.
- Ensure navigation callbacks use the correct ScreenManager screen names.
- Test registration and authentication error handling.
- Verify that logout clears locally stored authentication information.
- Avoid placing database passwords, access tokens, or other credentials directly in source code or Git commits.
- Run relevant tests before merging changes into the main branch.