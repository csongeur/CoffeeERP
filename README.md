# CoffeeERP

A Windows desktop application for coffee machine repair shops. Staff can locate a machine by shelf, follow a repair through pickup, record sales and review monthly totals in Hungarian forints.

**User guide in English and Hungarian** — [PDF](docs/CoffeeERP-Guide.pdf) · [Word](docs/CoffeeERP-Guide.docx) · [Sale form](docs/screenshots/sale-form.png) · [Financial summary](docs/screenshots/finance.png)

![CoffeeERP service queue with fictional records](docs/screenshots/service.png)

## Daily workflows

| Menu | What staff can do |
| --- | --- |
| Szervizek | Find a service record by ID, customer name or phone prefix. Record its shelf, repair status, price and notes. |
| Gépeladás | Register a sale, enter an optional buyer name and email address, and request a manual by email. |
| Nyers gépek | Track machines awaiting preparation by type, date, price and notes. |
| Hitelek | Maintain partner details, prices and items supplied on credit. |
| Pénzügy | Filter service and sales figures by year and month. The combined figure adds collected repairs and machine sales. |
| Nyomtatás | Print service and sales identifiers through the Windows print spooler. |
| Linkek | Open supplier, email, spreadsheet and invoicing shortcuts. |

## Architecture

The Hungarian desktop UI uses Tkinter and ttkbootstrap. The client sends JSON requests over HTTPS using an X-API-Key header. PHP endpoints use PDO to access MySQL. The desktop never needs a database password.

| Source | Responsibility |
| --- | --- |
| `main.py`, `login.py`, `root.py`, `main_root.py` | Startup, OS keyring, window and navigation |
| `*_felulet.py`, `matrica_nyomtatas.py` | Forms, lists, reporting and labels |
| `api_config.py`, `data_import.py`, `adat_seged.py` | HTTP calls, local lists, validation and formatting |
| `api/` | Authentication, input checks, data operations and email delivery |

## Set up a private deployment

**Prerequisite:** An existing compatible MySQL database is required. The source archive contains no schema or database dump. The API expects `szerviz`, `gepeladas`, `nyers_gepek` and `hitelek`. Check the field names in the PHP queries, including `gepeladas.nev` and `hitelek.verzio`.

1. Deploy only the contents of `api/` to an HTTPS PHP host with PDO MySQL. Include the hidden `.htaccess` on Apache or configure equivalent restrictions on another server.
2. In the deployed copy of `auth.php`, replace the **assignment** to `$API_KULCS` with a private key. Leave the placeholder rejection check unchanged. Set the four database parameters in `db.php`.
3. Configure the sender and manual URL in `email_config.php` and the warranty URL in `garancia_config.php`. Outbound messages require a working PHP mail transport.
4. Set `API_URL` in the workstation copy of `api_config.py` to the HTTPS API directory without a trailing slash. Keep configured copies outside the repository. Never commit credentials or customer exports.
5. On Windows, install Python with Tcl/Tk. From the project directory run these PowerShell commands.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Enter the key in the application prompt. The login module uses the OS keyring. Keep the logos and assets in their original locations. Printing requires a compatible label printer and Windows driver.

## Check the installation

Use a test database. Open **Szervizek**, then create a test sale with a unique number and an accented buyer name. Leave email delivery and printing unchecked. Refresh and reopen the sale to confirm the name and amount. Check the same month in **Pénzügy** before connecting production data.

Screenshots show the application with synthetic data in an offline Linux capture session. Fonts and button icons differ from Windows. No live database, mail delivery or physical printer was used for the screenshots.
