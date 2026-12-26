# ShopEasy — Fashion Store

A responsive Django fashion e-commerce starter project with:
- Login and registration (login is the first page)
- Home page with Women, Men and Kids collections
- Product listing with category, audience/gender, and price filters
- Product detail pages
- Session-based shopping cart
- Checkout and order history
- Django admin product management

## Run locally (Windows PowerShell)

1. Extract the ZIP file and open the `shopeasy_fashion` folder in VS Code.
2. Open the terminal in that folder.
3. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

4. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

5. Create database tables:

   ```powershell
   python manage.py migrate
   ```

6. Create your admin account:

   ```powershell
   python manage.py createsuperuser
   ```

7. Start the website:

   ```powershell
   python manage.py runserver
   ```

8. Open http://127.0.0.1:8000/ — the login page appears first.
   Register a customer account at `/register/`, then log in.
   Admin product management: http://127.0.0.1:8000/admin/

## Add products

Log in to `/admin/`, open **Store → Products**, and add products.
Choose audience (Women/Men/Kids), category, price, size, stock and an image URL.
Use publicly accessible image URLs for this starter version.

## Before public deployment

This is a learning/portfolio starter, not a production-hardened shop. Before taking real orders/payments:
- Set a strong secret key via an environment variable and set `DEBUG=False`.
- Configure allowed hosts, HTTPS, secure cookies and production database.
- Configure email verification/password reset.
- Integrate a trusted payment gateway; this project does not collect card details.
- Add shipping, tax, privacy and refund policies.
- Never commit `db.sqlite3`, secrets, passwords or `venv/` to GitHub.
