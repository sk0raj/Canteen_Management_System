"""Console entry point for the Campus Canteen Management System."""
from getpass import getpass
import os
import re
import shutil
import sys
from database import Database
from services.authentication_service import AuthenticationService
from services.canteen_service import CanteenService
from services.review_service import ReviewService
from services.order_service import OrderService
from services.token_service import TokenService
from services.management_service import ManagementService
from config import APP_NAME, CATEGORIES


class BackAction(Exception):
    """Raised when the user enters 0 to leave the current feature."""


# ── MEMBER 1: Terminal design, reusable prompts, menus, and tables ─────────
ANSI={
    'teal':'\033[38;5;43m','navy':'\033[38;5;25m','gold':'\033[38;5;220m',
    'green':'\033[38;5;78m','red':'\033[38;5;203m','muted':'\033[38;5;244m',
    'bold':'\033[1m','reset':'\033[0m',
}


def paint(text,color):
    """Use ANSI styling only in terminals that support it."""
    enabled=(hasattr(sys.stdout,'isatty') and sys.stdout.isatty()
             and os.environ.get('NO_COLOR') is None
             and os.environ.get('TERM','')!='dumb')
    return f"{ANSI[color]}{text}{ANSI['reset']}" if enabled else str(text)


def read_input(message):
    return input(paint(message,'teal'))


def print_menu(items):
    for line in items.splitlines():
        match=re.match(r'^(\s*)(\d+\.)(.*)$',line)
        if not match:
            print(paint(line,'muted'))
        elif match.group(2)=='0.':
            print(match.group(1)+paint(match.group(2)+match.group(3),'gold'))
        else:
            print(match.group(1)+paint(match.group(2),'teal')+match.group(3))


def print_heading(title,subtitle=''):
    terminal_width=shutil.get_terminal_size((80,20)).columns
    width=max(34,min(68,terminal_width-2))
    inner=width-4
    title=str(title)[:inner].center(inner)
    subtitle=str(subtitle)[:inner].center(inner)
    print(paint('╭'+'─'*(width-2)+'╮','teal'))
    print(paint('│  ','teal')+paint(title,'bold')+paint('  │','teal'))
    if subtitle.strip():print(paint('│  ','teal')+paint(subtitle,'muted')+paint('  │','teal'))
    print(paint('╰'+'─'*(width-2)+'╯','teal'))


def print_success(message):
    print(paint(f'✓ {message}','green'))


def pause():
    read_input("\nPress Enter or 0 to return to the dashboard...")


def ask(prompt, required=True, zero_is_back=True):
    while True:
        value=read_input(prompt).strip()
        if value=='0' and zero_is_back:raise BackAction()
        if value or not required:
            return value
        print("This field is required.")


def ask_int(prompt, minimum=1, allow_blank=False):
    while True:
        value=read_input(prompt).strip()
        if allow_blank and not value:
            return None
        if value=='0' and minimum>0:raise BackAction()
        try:
            number=int(value)
            if number>=minimum:
                return number
        except ValueError:
            pass
        print(f"Enter a whole number of at least {minimum}.")


def ask_rating(prompt):
    while True:
        value=read_input(prompt).strip()
        if value=='0':raise BackAction()
        try:
            rating=int(value)
            if 1<=rating<=5:return rating
        except ValueError:
            pass
        print('Enter a whole number from 1 to 5, or 0 to go back.')


def satisfaction_label(item):
    if not item['reviews']:return 'No ratings'
    average=item['average_rating']
    return f"{average*20:.0f}% ({average:.1f}/5)"


def ask_password(prompt):
    value=getpass(paint(prompt,'teal'))
    if value=='0':raise BackAction()
    return value


def ask_yes_no(prompt,default=None):
    while True:
        value=read_input(prompt).strip().lower()
        if value=='0':raise BackAction()
        if value in ('y','yes'):return True
        if value in ('n','no'):return False
        if not value and default is not None:return default
        print('Enter y or n, or 0 to go back.')


def show_table(headers, rows):
    rows=[tuple("" if x is None else str(x) for x in row) for row in rows]
    if not rows:
        print(paint("No records found.",'muted'))
        return
    widths=[max(len(str(headers[i])),*(len(row[i]) for row in rows)) for i in range(len(headers))]
    top='┌'+'┬'.join('─'*(w+2) for w in widths)+'┐'
    middle='├'+'┼'.join('─'*(w+2) for w in widths)+'┤'
    bottom='└'+'┴'.join('─'*(w+2) for w in widths)+'┘'
    print(paint(top,'teal'))
    print(paint('│','teal')+' '+paint(' │ '.join(str(v).ljust(widths[i]) for i,v in enumerate(headers)),'bold')+' '+paint('│','teal'))
    print(paint(middle,'teal'))
    for row in rows:
        print(paint('│','teal')+' '+' │ '.join(row[i].ljust(widths[i]) for i in range(len(headers)))+' '+paint('│','teal'))
    print(paint(bottom,'teal'))


class ConsoleApp:
    def __init__(self):
        self.db=Database()
        self.db.seed()
        self.auth=AuthenticationService(self.db)
        self.food=CanteenService(self.db)
        self.reviews=ReviewService(self.db)
        self.orders=OrderService(self.db)
        self.tokens=TokenService(self.db)
        self.management=ManagementService(self.db)

    # ── MEMBER 1: App start, sign-in, registration, and role dashboards ─────
    def run(self):
        print_heading(APP_NAME,'Campus food, reviews and token orders')
        print(paint('Type a menu number and press Enter. Password characters stay hidden while you type.','muted'))
        while True:
            print_menu("\n1. Sign in\n2. Register as a student\n0. Exit")
            choice=read_input("Type a number and press Enter: ").strip()
            if choice=='0':
                print("Goodbye.")
                return
            if choice=='2':
                try:self.register_student()
                except BackAction:print('Returned to the main menu.')
            elif choice=='1':
                try:
                    user=self.login()
                    if user:self.dashboard(user)
                except BackAction:print('Returned to the main menu.')
            else:
                print(paint("Choose 1, 2, or 0.",'red'))

    def login(self):
        email=ask("Email (0 goes back): ")
        password=ask_password("Password (typing is hidden; 0 goes back): ")
        user=self.auth.login(email,password)
        if not user:
            print(paint("Email or password is incorrect.",'red'))
            return None
        return user

    def register_student(self):
        print_heading('Student Registration','Create a student account')
        name=ask("Full name (0 goes back): ")
        email=ask("Email (0 goes back): ")
        password=ask_password("Password (at least 8 characters; typing is hidden; 0 goes back): ")
        try:
            self.auth.register_student(name,email,password)
            print_success("Student account created. You can now sign in.")
        except Exception as exc:
            print(paint(f"Registration failed: {exc}",'red'))
        pause()

    def dashboard(self,user):
        while True:
            print_heading(f"{user['role'].title()} Dashboard",user['name'])
            if user['role']=='admin':
                print_menu("1. Overview and canteens\n2. Add canteen\n3. Edit/deactivate canteen\n4. Create staff account\n5. Manage staff accounts\n6. List students\n7. Manage menu items\n8. Browse all menus\n9. View orders and reports\n10. Low-satisfaction alerts\n0. Back to main menu / log out")
                actions={'1':self.admin_overview,'2':self.add_canteen,'3':self.edit_canteen,'4':self.add_staff,'5':self.manage_staff,'6':self.list_students,'7':self.admin_manage_menu,'8':self.admin_menus,'9':self.admin_orders,'10':self.show_alerts}
            elif user['role']=='staff':
                print_menu("1. View menu\n2. Add food item\n3. Edit food item\n4. Toggle availability\n5. Delete food item\n6. View orders and tokens\n7. Verify/redeem token\n0. Back to main menu / log out")
                actions={'1':lambda:self.staff_menu(user),'2':lambda:self.add_item(user),'3':lambda:self.edit_item(user),'4':lambda:self.toggle_item(user),'5':lambda:self.delete_item(user),'6':lambda:self.staff_orders(user),'7':lambda:self.redeem_token(user)}
            else:
                print_menu("1. Browse menu\n2. Review a food item\n3. Place an order\n4. Order history\n5. Cancel a pending order\n0. Back to main menu / log out")
                actions={'1':self.student_menu,'2':lambda:self.student_review(user),'3':lambda:self.student_order(user),'4':lambda:self.student_orders(user),'5':lambda:self.student_cancel_order(user)}
            choice=read_input("Type a number and press Enter: ").strip()
            if choice=='0':
                print("Signed out.")
                return
            action=actions.get(choice)
            if action:
                try:
                    action(user) if user['role']=='admin' else action()
                except BackAction:
                    print('Returned to the dashboard.')
                    continue
                except (ValueError,KeyError) as exc:
                    print(paint(f"Could not complete that action: {exc}",'red'))
                except Exception as exc:
                    print(paint(f"Operation failed: {exc}",'red'))
                pause()
            else:
                print(paint("That is not a valid menu option.",'red'))

    # ── MEMBER 2: Administrator features, reports, and alerts ───────────────
    def canteens(self):
        return self.management.canteens(active_only=True)

    def choose_canteen(self,active_only=True):
        options=self.canteens() if active_only else self.all_canteens()
        show_table(('ID','Canteen','Location','Status'),[(x['id'],x['name'],x['location'],'Active' if x['active'] else 'Inactive') for x in options])
        if not options:return None
        ids={x['id'] for x in options}
        while True:
            cid=ask_int("Canteen ID (Enter or 0 goes back): ",allow_blank=True)
            if cid is None or cid in ids:return cid
            print("Choose an ID from the list.")

    def all_canteens(self):
        return self.management.canteens()

    def admin_overview(self,user):
        totals=self.management.overview()
        print_heading('Campus Overview','A quick look at current activity')
        print(paint(f"Active canteens  {totals['canteens']}    Students  {totals['students']}    Staff  {totals['staff']}    Orders  {totals['orders']}",'teal'))
        show_table(('ID','Canteen','Location','Status'),[(x['id'],x['name'],x['location'],'Active' if x['active'] else 'Inactive') for x in self.all_canteens()])

    def add_canteen(self,user):
        print_heading('Add Canteen','Enter the new canteen details')
        name=ask("Canteen name (0 goes back): ");location=ask("Location (0 goes back): ",False)
        self.management.add_canteen(name,location)
        print("Canteen added.")

    def edit_canteen(self,user):
        print_heading('Edit Canteen','Choose a canteen to update')
        cid=self.choose_canteen(active_only=False)
        if cid is None:return
        item=next(x for x in self.all_canteens() if x['id']==cid)
        name=ask(f"Name [{item['name']}] (0 goes back): ",False) or item['name']
        location=ask(f"Location [{item['location']}] (0 goes back): ",False) or item['location']
        active=ask_yes_no("Keep active? (y/n, Enter keeps current, 0 goes back): ",bool(item['active']))
        status=int(active)
        self.management.update_canteen(cid,name,location,status)
        print("Canteen updated.")

    def add_staff(self,user):
        print_heading('Create Staff Account','Choose the staff member’s assigned canteen')
        name=ask('Staff name (0 goes back): ');email=ask('Staff email (0 goes back): ');password=ask_password('Temporary password (8+ characters; typing hidden; 0 goes back): ')
        cid=self.choose_canteen()
        if cid is None:return
        self.management.create_staff(name,email,password,cid)
        print('Staff account created and assigned.')

    def manage_staff(self,user):
        print_heading('Staff Accounts','Select an account to update')
        rows=self.management.staff()
        show_table(('ID','Staff','Email','Canteen','Account'),[(r['id'],r['name'],r['email'],r['canteen_name'],'Active' if r['active'] else 'Disabled') for r in rows])
        if not rows:return
        sid=ask_int('Staff ID to manage (0 to cancel): ',minimum=0)
        if sid==0:return
        member=next((r for r in rows if r['id']==sid),None)
        if not member:raise ValueError('Staff ID not found.')
        print_menu('1. Change canteen assignment\n2. Reset password\n3. Enable/disable account\n0. Back')
        action=read_input('Choose (0 goes back): ').strip()
        if action=='1':
            cid=self.choose_canteen()
            if cid:
                self.management.assign_staff(sid,cid)
                print('Staff assignment updated.')
        elif action=='2':
            password=ask_password('New temporary password (typing is hidden; 0 goes back): ')
            self.management.reset_staff_password(sid,password)
            print('Staff password reset.')
        elif action=='3':
            active=0 if member['active'] else 1
            self.management.set_staff_active(sid,active)
            print('Staff account '+('enabled.' if active else 'disabled.'))
        elif action!='0':
            print('No changes made.')

    def admin_manage_menu(self,user):
        canteens=self.canteens()
        show_table(('ID','Canteen','Location'),[(x['id'],x['name'],x['location']) for x in canteens])
        if not canteens:return
        cid=ask_int('Canteen ID (0 goes back): ')
        canteen=next((x for x in canteens if x['id']==cid),None)
        if not canteen:raise ValueError('Choose an active canteen.')
        while True:
            print_heading('Menu Management',canteen['name'])
            print_menu('1. View food items\n2. Add food item\n3. Edit food item\n4. Toggle availability\n5. Remove from menu\n0. Back to administrator dashboard')
            action=read_input('Choose (0 goes back): ').strip()
            if action=='0':return
            try:
                if action=='1':
                    items=self.food.menu(cid)
                    show_table(('ID','Food','Category','Price','Available','Satisfaction'),[(x['id'],x['name'],x['category'],x['price'],'Yes' if x['available'] else 'No',satisfaction_label(x)) for x in items])
                elif action=='2':self.admin_add_item(cid)
                elif action=='3':self.admin_edit_item(cid)
                elif action=='4':self.admin_toggle_item(cid)
                elif action=='5':self.admin_archive_item(cid)
                else:print(paint('Choose one of the listed options.','red'))
            except BackAction:
                print(paint('Returned to the menu management options.','muted'))

    def admin_choose_item(self,canteen_id):
        items=self.food.menu(canteen_id)
        show_table(('ID','Food','Category','Price','Available'),[(x['id'],x['name'],x['category'],x['price'],'Yes' if x['available'] else 'No') for x in items])
        if not items:return None
        item_id=ask_int('Food item ID (0 goes back): ')
        item=next((x for x in items if x['id']==item_id),None)
        if not item:raise ValueError('Choose an active item from this canteen.')
        return item

    def admin_add_item(self,canteen_id):
        name=ask('Food name (0 goes back): ')
        description=ask('Description (0 goes back): ',False)
        price=ask('Price (0.00 or greater): ',zero_is_back=False)
        category=self.choose_category()
        self.food.save_item(canteen_id,name,description,price,category)
        print('Food item added to the selected canteen.')

    def admin_edit_item(self,canteen_id):
        item=self.admin_choose_item(canteen_id)
        if not item:return
        name=ask(f"Name [{item['name']}] (0 goes back): ",False) or item['name']
        description=ask(f"Description [{item['description']}] (0 goes back): ",False) or item['description']
        price=ask(f"Price [{item['price']}] (blank keeps current): ",False,zero_is_back=False) or str(item['price'])
        category=self.choose_category()
        self.food.save_item(canteen_id,name,description,price,category,item['id'])
        print('Food item updated.')

    def admin_toggle_item(self,canteen_id):
        item=self.admin_choose_item(canteen_id)
        if item:
            with self.db.connect() as c:c.execute('UPDATE menu_items SET available=1-available WHERE id=? AND canteen_id=? AND active=1',(item['id'],canteen_id))
            print('Availability changed.')

    def admin_archive_item(self,canteen_id):
        item=self.admin_choose_item(canteen_id)
        if item and ask_yes_no(f"Remove {item['name']} from this menu? (y/n, 0 goes back): "):
            self.food.archive_item(canteen_id,item['id'])
            print('Food item removed from the active menu; order and review history is retained.')

    def list_students(self,user):
        print_heading('Registered Students')
        rows=self.management.students()
        show_table(('ID','Student','Email','Registered','Account'),[(r['id'],r['name'],r['email'],r['created_at'],'Active' if r['active'] else 'Disabled') for r in rows])

    def admin_menus(self,user):
        print_heading('All Canteen Menus','Availability and satisfaction overview')
        items=self.food.menu()
        show_table(('Canteen','ID','Food','Category','Price','Available','Avg rating','Satisfaction'),[(x['canteen_name'],x['id'],x['name'],x['category'],x['price'],'Yes' if x['available'] else 'No',(f"{x['average_rating']:.1f}/5" if x['reviews'] else 'No ratings'),satisfaction_label(x)) for x in items])

    def admin_orders(self,user):
        print_heading('Orders & Reports','Orders, redemption status and popular foods')
        rows=self.management.orders()
        pending=[r for r in rows if r['status']=='Pending']
        print_heading('Pending Orders',f'{len(pending)} waiting for collection')
        show_table(('Order','Student','Canteen','Token','Issued','Expires','Status'),[(r['id'],r['student'],r['canteen'],r['token'],r['issued_at'],r['expires_at'],r['status']) for r in pending])
        show_table(('Order','Student','Canteen','Token','Issued','Expires','Status'),[(r['id'],r['student'],r['canteen'],r['token'],r['issued_at'],r['expires_at'],r['status']) for r in rows])
        summary,popular,by_canteen=self.management.report()
        print(f"\nOrder report: {summary['total'] or 0} total, {summary['redeemed'] or 0} redeemed, {summary['expired'] or 0} expired")
        print('Top ordered foods:')
        show_table(('Food','Quantity','Order value (Tk)'),[(x['name'],x['quantity'],f"{x['value']:.2f}") for x in popular])
        print('Orders by canteen:')
        show_table(('Canteen','Orders'),[(x['name'],x['orders']) for x in by_canteen])

    def show_alerts(self,user):
        print_heading('Satisfaction Alerts','Average rating below 2.5/5 (50%)')
        items=self.reviews.notifications()
        show_table(('ID','Created','Alert','Read'),[(x['id'],x['created_at'],x['message'],'Yes' if x['read_at'] else 'No') for x in items])
        unread=[x['id'] for x in items if not x['read_at']]
        if unread:
            notification_id=ask_int('Enter unread alert ID to mark read (0 goes back): ',minimum=0)
            if notification_id:
                if notification_id not in unread:raise ValueError('Choose an unread alert ID shown above.')
                self.reviews.mark_read(notification_id)
                print('Alert marked as read.')

    # ── MEMBER 2: Staff features for assigned canteen menus and orders ──────
    def staff_canteen(self,user):
        return self.food.staff_canteen_id(user['id'])

    def staff_menu(self,user):
        self.staff_canteen(user)
        items=self.food.staff_menu(user['id'])
        print_heading('Canteen Menu','Food items and availability')
        show_table(('ID','Food','Category','Price','Available','Introduced'),[(x['id'],x['name'],x['category'],x['price'],'Yes' if x['available'] else 'No',x['introduced_at']) for x in items])

    def add_item(self,user):
        print_heading('Add Food Item','This item will be added to your assigned canteen')
        cid=self.staff_canteen(user);name=ask('Food name (0 goes back): ');description=ask('Description (0 goes back): ',False);price=ask('Price (0.00 or greater): ',zero_is_back=False)
        category=self.choose_category()
        self.food.save_item_for_staff(user['id'],name,description,price,category)
        print('Food item added.')

    def choose_category(self):
        for i,cat in enumerate(CATEGORIES,1):print(f'{i}. {cat}')
        index=ask_int('Category number (0 goes back): ')
        if index>len(CATEGORIES):raise ValueError('Unknown category.')
        return CATEGORIES[index-1]

    def choose_staff_item(self,user):
        cid=self.staff_canteen(user);items=self.food.staff_menu(user['id'])
        show_table(('ID','Food','Category','Price','Available'),[(x['id'],x['name'],x['category'],x['price'],'Yes' if x['available'] else 'No') for x in items])
        iid=ask_int('Food item ID (0 goes back): ',minimum=0)
        item=next((x for x in items if x['id']==iid),None)
        if iid and not item:raise ValueError('Item is not in your assigned canteen.')
        return cid,item

    def edit_item(self,user):
        print_heading('Edit Food Item','Choose a food item from your canteen')
        cid,item=self.choose_staff_item(user)
        if not item:return
        name=ask(f"Name [{item['name']}] (0 goes back): ",False) or item['name'];desc=ask(f"Description [{item['description']}] (0 goes back): ",False) or item['description']
        price=ask(f"Price [{item['price']}] (blank keeps current): ",False,zero_is_back=False) or str(item['price'])
        cat_input=ask(f"Category [{item['category']}] (blank keeps current; 0 goes back): ",False)
        category=self.choose_category() if cat_input else item['category']
        self.food.save_item_for_staff(user['id'],name,desc,price,category,item['id']);print('Food item updated.')

    def toggle_item(self,user):
        print_heading('Change Availability')
        _,item=self.choose_staff_item(user)
        if item:
            self.food.toggle_availability_for_staff(user['id'],item['id'])
            print('Availability changed.')

    def delete_item(self,user):
        print_heading('Remove Food Item','Past order and review history will be retained')
        _,item=self.choose_staff_item(user)
        if item and ask_yes_no(f"Remove {item['name']} from the menu? (y/n, 0 goes back): "):
            self.food.archive_item_for_staff(user['id'],item['id'])
            print('Food item removed from the active menu; existing order/review history was retained.')

    def staff_orders(self,user):
        print_heading('Incoming Orders','Orders and collection tokens for your canteen')
        rows=self.management.orders_for_staff(user['id'])
        show_table(('Token','Student','Items','Total Tk','Issued','Expires','Status'),[(r['token'],r['student'],r['items'],f"{r['total']:.2f}",r['issued_at'],r['expires_at'],r['status']) for r in rows])

    def redeem_token(self,user):
        print_heading('Redeem Collection Token')
        self.staff_canteen(user);token=ask('Student token (0 goes back): ')
        self.tokens.redeem(token,user)
        print('Token accepted. The order is marked as redeemed.')

    # ── MEMBER 3: Student browsing, reviews, orders, and history ────────────
    def student_menu(self):
        canteens=self.canteens()
        print_heading('Browse Canteens','Choose a place to eat')
        show_table(('ID','Canteen','Location'),[(x['id'],x['name'],x['location']) for x in canteens])
        if not canteens:return []
        cid=ask_int('Canteen ID (0 goes back): ')
        chosen=next((x for x in canteens if x['id']==cid),None)
        if not chosen:raise ValueError('Choose an active canteen.')
        print_heading('Food Menu',chosen['name'])
        print_menu('1. All categories\n'+'\n'.join(f'{i}. {cat}' for i,cat in enumerate(CATEGORIES,2))+'\n0. Back')
        catnum=ask_int('Category number (0 goes back): ')
        category=None if catnum==1 else CATEGORIES[catnum-2] if 2<=catnum<=len(CATEGORIES)+1 else None
        if catnum>len(CATEGORIES)+1:raise ValueError('Unknown category.')
        items=self.food.menu(cid,category)
        fresh=self.food.new_arrivals(items)
        if fresh:
            print(paint('\n★  NEW ARRIVALS  ·  first seven days','gold'))
            for item in fresh:print(paint(f"  ✦ {item['name']} — Tk {item['price']:.2f}",'gold'))
        show_table(('ID','Food','Category','Price','Availability','Avg rating','Satisfaction'),[(x['id'],x['name'],x['category'],f"Tk {x['price']:.2f}",'Available' if x['available'] else 'Unavailable',(f"{x['average_rating']:.1f}/5" if x['reviews'] else 'No ratings'),satisfaction_label(x)) for x in items])
        return items

    def student_review(self,user):
        print_heading('Food Review','Submit or update your vote')
        items=self.student_menu()
        if not items:return
        iid=ask_int('Food item ID to review (0 goes back): ')
        if not any(x['id']==iid for x in items):raise ValueError('Choose an available item from the displayed menu.')
        rating=ask_rating('Your rating (1 to 5 stars, 0 goes back): ')
        comment=ask('Comment (optional; 0 goes back): ',False)
        self.reviews.submit(user['id'],iid,rating,comment)
        print('Your rating was saved. Satisfaction is the average rating divided by 5.')

    def student_order(self,user):
        print_heading('Place Food Order','Choose available food from one canteen')
        items=self.student_menu()
        if not items:return
        iid=ask_int('Food item ID to order (0 goes back): ');item=next((x for x in items if x['id']==iid),None)
        if not item:raise ValueError('Choose an available item from the displayed menu.')
        if not item['available']:raise ValueError('That item is currently unavailable.')
        cart={iid:ask_int('Quantity (0 goes back): ')}
        all_canteen_items=self.food.menu(item['canteen_id'],available_only=True)
        while ask_yes_no('Add another food from this canteen? (y/n, 0 cancels order): '):
            show_table(('ID','Food','Category','Price'),[(x['id'],x['name'],x['category'],f"Tk {x['price']:.2f}") for x in all_canteen_items])
            more_id=ask_int('Food item ID (0 cancels order): ')
            more=next((x for x in all_canteen_items if x['id']==more_id),None)
            if not more:print('Choose an available item from this menu.');continue
            cart[more_id]=cart.get(more_id,0)+ask_int('Quantity (0 cancels order): ')
        token=self.orders.place_order(user['id'],cart)
        total=sum(next(x['price'] for x in all_canteen_items if x['id']==iid)*quantity for iid,quantity in cart.items())
        print(f"Order placed. Estimated total: Tk {total:.2f}. Your token is {token}. It expires one hour after issue.")

    def student_orders(self,user):
        print_heading('Order History','Tokens, order contents and status')
        rows=self.orders.student_history(user['id'])
        show_table(('Order','Token','Issued','Expires','Status','Canteen','Items','Total Tk'),[(r['id'],r['token'],r['issued_at'],r['expires_at'],r['status'],r['canteen'],r['foods'],f"{r['total']:.2f}") for r in rows])

    def student_cancel_order(self,user):
        print_heading('Cancel Pending Order','Only your own unredeemed orders can be cancelled')
        rows=[r for r in self.orders.student_history(user['id']) if r['status']=='Pending']
        show_table(('Order','Token','Canteen','Items','Total Tk','Expires'),[(r['id'],r['token'],r['canteen'],r['foods'],f"{r['total']:.2f}",r['expires_at']) for r in rows])
        if not rows:return
        order_id=ask_int('Order ID to cancel (0 goes back): ')
        if not any(row['id']==order_id for row in rows):raise ValueError('Choose a pending order shown above.')
        if ask_yes_no('Cancel this order? (y/n, 0 goes back): '):
            self.orders.cancel_order(user['id'],order_id)
            print('Order cancelled. Its token can no longer be redeemed.')


# ── Launch the interactive console app ─────────────────────────────────────
if __name__=='__main__':
    if not sys.stdin.isatty():
        print('This app needs an interactive terminal. In VS Code, choose Terminal > New Terminal and run `py main.py`, or press F5 with the Campus Canteen (Integrated Terminal) profile. Do not use Run Code / the Output panel.')
        raise SystemExit(2)
    try:
        ConsoleApp().run()
    except (KeyboardInterrupt,EOFError):
        print('\nSession ended.')
