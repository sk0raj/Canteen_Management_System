# Four-person code showcase

You do not need to explain every line. Find the named heading in the file and describe what that group of code does.

## Member 1 — App screen and sign-in

Show how people use the program and get the right dashboard.

- `main.py` — **Terminal appearance and reusable input/table helpers**: makes the terminal menus and tables easier to read.
- `main.py` — **App start, sign-in, registration, and role dashboards**: starts the app, lets students register, signs users in, and opens the admin, staff, or student menu.
- `services/authentication_service.py` — `AuthenticationService`: checks passwords and creates student accounts.

## Member 2 — Admin, canteens, staff, and food menus

Show how the admin and staff set up canteens and manage food.

- `main.py` — **Administrator features**: admin canteens, staff accounts, menu management, pending orders, reports, and alerts.
- `main.py` — **Staff features**: staff menu, food changes, orders, and token redemption.
- `services/management_service.py` — `ManagementService`: saves admin changes and prepares reports.
- `services/canteen_service.py` — `CanteenService`: reads and updates canteens and food; handles categories, availability, and New Arrivals.

## Member 3 — Student features

Show what a student can see and do.

- `main.py` — **Student features**: browse food, give a 1–5 star review, place/cancel orders, and see order history.
- `services/review_service.py` — `ReviewService`: saves 1–5 star ratings and creates low-satisfaction alerts.
- `services/order_service.py` — `OrderService`: saves an order and creates its collection token.

## Member 4 — Database and token verification

Show where the app keeps its information and how staff complete an order.

- `database.py` — **Time and password security helpers**: protects saved passwords and records dates.
- `database.py` — **SQLite connections, schema/migrations, and demo account seeding**: creates the database tables and example accounts/food.
- `services/token_service.py` — `TokenService`: checks that a token is valid, unexpired, and redeemed only once by the right canteen staff.
- `config.py`: holds shared settings, such as food categories and token lifetime.

## Easy demo order

1. Member 1 introduces the terminal menus and signs in.
2. Member 2 shows admin canteen/staff setup and food menu management.
3. Member 3 browses food, submits a review, places an order, and shows history.
4. Member 4 explains how database records and one-time token redemption work.

Start the app in the VS Code terminal with `python main.py`. Demo logins are in `README.md`.
