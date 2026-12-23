# Campus Canteen Management System

A console-based campus canteen application built with Python's standard library and SQLite. It runs in the VS Code integrated terminal or a normal Windows terminal. It uses ANSI color accents, boxed section headings, and bordered tables when the terminal supports them, and switches to plain text when it does not. It does not open a desktop GUI, use a web server, or require third-party packages.

## Run in VS Code on Windows

1. Open this project folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Check that Python is available with `py --version` (Python 3.10 or newer recommended).
4. Start the program with `py main.py`. If your system has no `py` launcher, run `python main.py`.
5. The SQLite database `campus_canteen.db` is created and seeded on first launch.

You can also press **F5** and select **Campus Canteen (Integrated Terminal)**. At menus type the option number and press Enter; in a form prompt enter `0` to go back. The console has no clickable controls. Do not run it with the Code Runner **Run Code** button or send it to the **Output** panel; those do not accept interactive input. Password characters are hidden while typing, so type the password and press Enter even though it does not appear.

To run the automated checks from the same terminal, use `py -m unittest discover -v`.

If VS Code reports that Python is missing, install Python from python.org, enable **Add Python to PATH**, and reopen VS Code. The app needs no pip install step.

## Demo accounts

| Role | Email | Password |
| --- | --- | --- |
| Administrator | `admin@campus.local` | `Admin123!` |
| Staff - Central Canteen | `central@campus.local` | `canteen123` |
| Staff - Lakeview Cafe | `cafe@campus.local` | `canteen123` |
| Student | `student@campus.local` | `student123` |

Use the **Register as a student** option to create another student account. Demo credentials are for evaluation only; replace them before a real deployment.

## Console workflows

- **Administrator:** overview, add/edit/deactivate canteens, create/manage/reassign staff, list students, manage menu items for each canteen, review pending and completed orders, and review or mark below-50% satisfaction alerts as read.
- **Canteen staff:** manage food in the assigned canteen, set availability, view tokens, and redeem valid tokens. Admins can disable accounts, reassign staff, and reset passwords.
- **Student:** browse active canteens by menu category, see seven-day New Arrivals and unavailable items, submit/update a 1–5 star rating, build a multi-food order, cancel their own pending order, and check detailed token status/history.

Staff actions use the signed-in staff account's canteen ID for their reads and writes. Orders cannot include unavailable food. A student can combine foods from multiple categories at the selected canteen in one order and cancel their own pending, unredeemed order. Staff order views include the ordered foods and total. Each token expires one hour after issuance and can be redeemed once by staff assigned to that canteen. Payment is collected at the counter.

## Database relationships

- `users` contains each account, its PBKDF2-HMAC-SHA256 password hash and role, plus the assigned canteen for staff.
- `active` flags on users, canteens, and menu items allow the administrator to disable accounts or remove records from current views while retaining transaction history.
- A `canteen` has many `menu_items`. Each menu item stores one of Breakfast, Lunch, Beverages, or Snacks and its introduction timestamp.
- `reviews` links a student and menu item. A unique constraint permits one editable 1–5 star rating per student/item. Satisfaction is average stars divided by five; admins are alerted below 50%.
- `orders` links a student and one canteen. `order_items` stores the ordered item, quantity, and price. A one-to-one `tokens` record stores the unique token and expiration.
- `notifications` stores low-satisfaction states once per item and review state to avoid repeated alerts for unchanged counts.

The seed process uses insert-if-missing behavior, so launching again does not duplicate demonstration rows. SQLite foreign keys are enabled on each connection.

## Project structure

For a short feature-to-code map with the section names to find during a presentation, see [CODE_GUIDE.md](CODE_GUIDE.md).

```text
main.py                     Console menus and role-based workflows
config.py                   App settings, database path, categories
database.py                 SQLite schema, PBKDF2, demo seed
services/authentication_service.py
services/management_service.py
services/canteen_service.py
services/review_service.py
services/order_service.py
services/token_service.py
DEVELOPMENT_PROGRESS.md     Weighted requirement and verification log
requirements.txt            No third-party dependencies
```

Use Ctrl+C to end a session. Do not delete `campus_canteen.db` if you need to keep registrations, menu edits, reviews, and orders.
