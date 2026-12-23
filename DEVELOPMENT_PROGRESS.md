# Development progress

This build is a console application for the VS Code integrated terminal. No Tkinter or desktop GUI is used. Colors, box headings and table borders are rendered when the terminal supports ANSI styling; captured/non-interactive output stays plain.

## Weighted checkpoint (100 points)

| Area | Weight | Status | Source | Verification / remaining work | Verified points |
| --- | ---: | --- | --- | --- | ---: |
| Database and architecture | 10 | Tested | `database.py`, `config.py`, `services/` | Seed repeatability, migrations, foreign keys and connection cleanup tested | 10 |
| Authentication and role access | 10 | Tested | `services/authentication_service.py`, `main.py` | PBKDF login, student-only registration, disabled accounts and all three role menus tested | 10 |
| Canteen and staff management | 10 | Tested | `main.py`, `services/management_service.py` | Add/edit/deactivate and staff creation, assignment, password reset and disabling tested | 10 |
| Menu management and categories | 15 | Tested | `main.py`, `services/canteen_service.py` | Staff CRUD, admin canteen-specific menu add/edit/archive, four categories and back navigation tested | 15 |
| Student menu browsing | 10 | Tested | `main.py`, `services/canteen_service.py` | Categories, availability display and role menu tested | 10 |
| New Arrivals | 10 | Tested | `main.py`, `config.py`, `database.py`, `services/canteen_service.py` | Seven-day boundary, future timestamp and unavailable item checks pass | 10 |
| Reviews and satisfaction | 10 | Tested | `services/review_service.py`, `database.py` | Role restriction, editable vote, satisfaction percentage and threshold tested | 10 |
| Administrator notifications | 5 | Tested | `services/review_service.py`, `main.py` | Alert details, state de-duplication and read action tested | 5 |
| Orders and tokens | 15 | Tested | `services/order_service.py`, `services/token_service.py`, `main.py`, `database.py` | Multi-item order/history, total, exact expiry, scope, unavailable rejection and one-time redemption tested | 15 |
| Validation, testing, documentation | 5 | Tested | `README.md`, `tests/`, `.vscode/launch.json` | Compile check, 25 tests, launch profile and interactive flow pass; style helpers also tested with captured output | 5 |

**Verified progress: 100/100 against the pasted functional requirements.** On Python 3.15.2, compilation passed and `py -m unittest discover -v` passed all 25 tests. A live pseudo-terminal run also completed student ordering, staff token redemption, and repeated-token rejection. Proposal-only wording or scope differences remain unverified because the PDF content was unavailable.

## Functional checklist

| Requirement | Status | Notes / remaining work |
| --- | --- | --- |
| Console-only launch and numbered role menus | Tested | `py main.py`; interactive pseudo-terminal and F5 profile verified |
| PBKDF2 authentication and student-only registration | Tested | Demo accounts seed idempotently; registration and role menus covered |
| Admin canteen overview, add/edit/deactivate | Tested | Inactive canteens are hidden from student selection |
| Admin staff creation and assignment changes | Tested | Create, assign, disable/enable and reset flows covered |
| Student list, all menus, order report, alerts | Tested | Reports and notification details/read action verified |
| Admin food menu CRUD across canteens | Tested | Admin can choose a canteen and add/edit/toggle/archive menu items; test covers adding |
| Back navigation from feature prompts | Tested | Enter `0` at prompts and `0. Back` in feature menus; tests cover cancellation and the menu sub-menu |
| Terminal visual styling | Tested | ANSI accents, boxed headings, bordered tables and plain output fallback have automated coverage |
| Staff menu CRUD, availability, assigned canteen restriction | Tested | CRUD, availability, archive behavior and staff scoping tested |
| Four menu categories and student filtering | Tested | Breakfast, Lunch, Beverages, Snacks |
| Seven-day New Arrivals | Tested | Date boundary uses stored `introduced_at` values |
| One editable review per student and satisfaction | Tested | Unique student/item review, vote update and percentage verified |
| Low-satisfaction admin alert | Tested | Review counts and percentage are shown; duplicate state suppressed |
| Order token, one-hour expiry, single redemption | Tested | Exact lifetime, assigned staff, expired and reused-token rejection tested |
| Approved proposal conformity | Needs Revision | Compare proposal-specific details before formal submission; the PDF content was not available to inspect |

## VS Code demonstration steps

1. Open the project folder in VS Code and choose **Terminal → New Terminal** (or press **F5** with the included integrated-terminal profile).
2. Type menu numbers and press Enter. Password characters are hidden as you type. Sign in with the demo admin account from the README.
3. Create a canteen and staff account, then sign out and sign in as that staff member to add a menu item.
4. Sign in as the demo student, browse the new item, submit a review, and place an order.
5. Sign in as the assigned staff account to verify and redeem its token; try the token a second time to confirm rejection.
6. Compare any additional proposal-only details before formal submission.
