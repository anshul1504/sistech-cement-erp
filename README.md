# Sistech Cement ERP

A runnable first implementation of the supplied Cement Manufacturing ERP SRS using **HTML, CSS, JavaScript and Bootstrap 5** with a **Python Django** backend. Bootstrap assets are included locally, so the interface works without a CDN connection.

Complaint/CAPA and quotation site-access hardening is implemented, including scoped reports and work queues. Scheme accruals now enforce site access; payouts, statements and financial dashboards require explicit company-finance scope. See [access controls and verification boundaries](docs/ACCESS_HARDENING.md). Full SRS completion and production acceptance remain pending.

The remaining SRS work and acceptance gates are tracked in [SRS completion](docs/SRS_COMPLETION.md). Administrator-managed temporary account expiry, [sensitive web action reauthentication](docs/SENSITIVE_AUTHENTICATION.md) and [dated delegation for 37 configured approval actions](docs/APPROVAL_DELEGATION.md) are implemented; [configured approval routing and unavailable-staff handoff](docs/WORK_HANDOFF.md) are implemented. Reviewed CRM owner changes now return pending onboarding for resubmission and retain reviewer evidence; onboarding KYC/credit/activation now support stage-specific routing and dated delegation with retained reviewer independence. Complaint decision/closure and CAPA verification now support independent routed/delegated review, including retained former owners and creator/implementer exclusions. Recognition usage verification and winner publication now support independent routing/delegation; all recorded rank contributors stay makers. Reward delivery retains actual actor/time and rejects conflicting retries. Recipe/BOM versions and dispatch weight exceptions now support independent routed/delegated approval with current-reading checks. Recipe effective-version approval also prevents stale draft/scheduled formula rollback while preserving existing batches. Remaining approval inventory, production scheduling and SRS scope remain separate work. Previewed dated dealer ownership transfer now preserves assignment history and links future stops to independently reviewed replacement routes. Independently reviewed finite beat execution cover is implemented for outstanding visits/follow-ups, retaining original ownership and actual executors.

Approved freight bills now support retained late-POD recovery requests with independent direct/delegated review. Posted adjustments reduce effective liability; already-paid reductions become vendor credits usable in subsequent net bank payments. Pending payments require explicit cancellation/reallocation, and release rechecks current POD evidence and credit backing. Current and cutoff-date finance controls include the adjustments. Original approved claims and paid allocations stay retained. Reviewed POD corrections now retain before/after evidence and can restore liability through a separate signed recovery adjustment. Approved [non-cash vendor offsets](docs/NON_CASH_SETTLEMENT.md) now settle equal bills/credits without a bank or UTR, including retained reversal and current/historical reconciliation. [Incoming vendor-credit bank refunds](docs/VENDOR_REFUNDS.md) now support independent review, actual value-date receipt and retained reversal. Customer/deposit refunds, excess contractual damages and PostgreSQL concurrency/company acceptance remain pending; see [freight controls](docs/FREIGHT_APPROVALS.md).

[Reviewed CRM duplicate prospect consolidation](docs/CRM_DUPLICATE_MERGE.md) now preserves original history and canonical links, supports independent site-scoped review/delegation, holds unresolved active work and excludes duplicate opportunities/follow-ups. Master/customer deduplication and remaining SRS work stay pending.

## Run locally on Windows

Python 3.12 or newer is recommended. Open PowerShell in this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py setup_roles
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py set_login_email admin your-email@your-company.com
.\.venv\Scripts\python.exe manage.py runserver
```

Replace `your-email@your-company.com` with your real mailbox, configure SMTP in `.env`, then open **http://127.0.0.1:8000/**. The seed command prints a generated password for `admin`, `operator` and `approver`. It will refuse to overwrite existing demo users. Configure a unique real login email for each demo account before using OTP. For a clean installation without sample data, replace `seed_demo` with `createsuperuser` and provide your real email during account creation.

Use `admin` for master data and the **Access control** workspace at `/accounts/access/` to create team members, edit role matrices and assign sites. Use `operator` to create and submit an order, then sign in as `approver` to approve it. The creator cannot approve their own order, including when the creator is a superuser. Each non-superuser needs both role permissions and a SiteAccess assignment. Super administrator accounts are managed separately at `/admin/`.

## Modules and navigation

After sign-in, `/` shows **one tile per module** the user may open — Sales & CRM, People & network,
Procurement, Plant & quality, Stock & warehouse, Logistics, Finance & accounts, Dashboards & reports,
Setup & admin (and *My dealer account* for linked dealers) — each with the number of approvals and tasks
waiting in it, plus the *Waiting for you* list. Opening a module (`/m/<key>/`) lands on that module's
dashboard; the sidebar then lists **only that module's pages** (with *All modules* to go back) and the
dashboard tabs show only that module's dashboards. The grid button in the top bar switches module from
anywhere, and ⌘K search still finds every page the user may open. Opening a page of another module (for
example an invoice from an order) moves the sidebar to that module; pages outside the menu keep the
module they were opened from. A user with only one working module goes straight into it. The former
home KPIs are the *Overview* dashboard (`/dashboards/overview/`). Module definitions: `erp/context.py`
(`MODULES`). Shared spacing / filter-bar / tab rules: `static/erp/polish.css`.

## TDS quarterly return (26Q working file)

`/tds/return/` (Finance → TDS → *Quarterly return (26Q)*) lists every posted TDS deduction of the chosen quarter with the
deductee's PAN, deductee code, section, amount paid/credited, TDS and the challan (BSR, date, CIN) that deposited it,
and the checks to clear before filing: missing or malformed PAN (206AA, shown as PANNOTAVBL), deductions without a
challan, challans whose amount differs from the deductions linked to them. *Download 26Q file (CSV)* gives the deductee
annexure in the column order of the return preparation utility; the export is audited. Deductions from supplier
invoices, freight bills and channel commission all appear.

## Secondary sales (dealer → retailer)

Dealers note what they sold on to retailers at *My dealer account → Sales to retailers* (only their own retailers from
the People network, or a typed shop name). The sales team sees **Sales & CRM → Secondary sales**: per dealer, MT bought
from Sistech (invoices minus credit notes) against MT sold on, sell-through %, estimated stock added and retailers
served; top retailers; and all entries. With `manage_secondarysale` they can add entries for any dealer or import the
monthly CSV (dealer code, retailer code or shop name, product code, quantity, date, rate — all rows or none). Entries
are never edited; a wrong one is cancelled with a reason. Rules: `erp/secondary.py`.

## Dealer order requests

A linked dealer login (*My dealer account → Request an order*, `/dealer/orders/`) asks for up to 10 cement/TMT products
with quantities, a needed-by date, delivery address and a note. The page shows today's list rate per product, the
estimated value incl. GST, the credit limit, available credit and overdue, and warns when the request is above the
available credit. The dealer sees every request's status, the decline reason or the sales order it became, and can
cancel while it waits. The sales team (anyone who may create sales orders) reviews them at *Sales & CRM → Dealer
requests* (also counted in *My work*): **Create draft sales order** at one of their own plants/depots — priced from the
price list for that plant, with the request number as customer reference — or **Decline** with a reason the dealer sees.
The draft then follows the normal submit → independent approval with credit, price and stock checks. Rules:
`erp/dealer_orders.py`.

## Channel commission (C&F, promoters, handling agents, distributors)

`/channel-commission/` (Sales & CRM → Channel commission). A **rate** is the agreed commission for one channel partner —
₹ per MT or % of net sales — on its whole network below (People upline) or only the partners directly under it, with
start/end dates. Sales drafts it; a different user approves (`approve_channelrate`); two approved rates of one partner
cannot cover the same date. A **run** (company finance, `add_channelrun`) calculates, for every approved rate, the
cumulative commission on posted invoices minus credit notes (before GST, all plants) of the counted partners from the
rate's start, minus what earlier approved runs gave, so returns after a payout come back as a recovery line. Approval by
a different user (`approve_channelrun`) posts Dr Channel commission (5810) / Cr Trade payable (partner) / Cr TDS payable,
and records 194H TDS (when the partner's TDS section is 194H) for the challan. The net appears as an open item of that
partner under **Payments** and is paid with the usual propose → approve → release flow; the payment voucher PDF names
the run. The partner page's *Channel network* card shows the current rate, earned and due. Rules: `erp/channel_commission.py`.

## Sales team charts

`/sales/team/` (Sales & CRM → Sales team, for sales managers and management) shows who sold how much in the
chosen period: a ranked bar chart, a monthly trend line for the top people, and a table with net sales, MT,
₹/MT, invoices, customers, collections, target and achievement %, open orders. Each name opens
`/sales/team/<user>/`: the person's KPIs, a 12-month bar chart with the monthly target marked (green when
met), product mix, top customers and recent invoices. A sales executive can open only their own page
(*My charts* on the Overview). Sales belong to the person who created the order, net of credit notes,
before GST, for the plants the viewer can access. Charts are server-built SVG/CSS (`erp/team.py`).

The interface is kept calm: one-line page intros with *More*, no repeated tab bars where the module
sidebar already lists the pages, plain-language labels, and a single spacing / filter pattern.

## Authentication and access control

- Poppins fonts are hosted locally with their SIL Open Font License. Authentication pages share a responsive interface, keyboard focus states, field errors and password visibility toggles.
- Branding follows the supplied Sistech Cement & TMT reference: deep blue, golden-yellow and cement-grey, with readable high-contrast Poppins text. Local full/compact SVG logos and a roof-symbol favicon replace the temporary S badge. These assets are clean vector recreations of the supplied raster reference; the original raster is not bundled. `scripts/build_brand_assets.py` maintains the vector geometry. OTP email embeds a PNG logo as an inline CID attachment, with a text fallback, so it does not need a remote image URL.
- Sign in using a case-insensitive email address or username. Ambiguous legacy emails and disabled users are rejected. The team editor enforces case-insensitive email/username uniqueness for new accounts; existing duplicates must be corrected by an administrator.
- Sessions expire when the browser closes by default, with an optional 8-hour persistent session. Browser session restore can retain session cookies. Password change keeps the current session and invalidates other sessions. Password reset links expire after 30 minutes and cannot be reused.
- Login (including `/admin/login/`) has persistent hashed identifier/IP throttle windows: five identity attempts and thirty IP attempts in fifteen minutes. Successful login clears its identity counter. Password recovery uses equivalent windows and generic confirmation for unknown/disabled addresses. Current-password checks are also limited. Run `python manage.py purge_auth_limits` daily to clear expired counters. Production reverse-proxy rate limiting and concurrent PostgreSQL testing remain necessary.
- Forgot password, reset link sent, new password, invalid/expired link, reset complete, change password, signed out, access help and My account pages are implemented. There is no public registration; administrators create company accounts.
- **OTP is required by default for username and email sign-ins**, including admin. `EMAIL_OTP_SKIP_FOR_USERNAME=1` is an explicit password-only username override for local evaluation; leave it at `0` for normal use. Existing username-only sessions are signed out when the override is disabled. Existing ignored local configuration can override this default.
- **Two-step email OTP login** (email sign-ins, or all sign-ins when the username skip is off), including `/admin/login/`: validate password → send 6-digit code → verify code → create authenticated session. Codes expire after five minutes, permit five attempts, are bound to the initiating browser, and are stored only as password hashes. Resend requires 60 seconds, invalidates earlier codes and is rate limited; verification also has a shared ten-attempt window. Pre-authentication ends after fifteen minutes. Disabled users and changed passwords/emails invalidate pending challenges. Delivery failure never authenticates the user. Password-only sessions from before activation are signed out and must complete the new flow.
- The SMTP sender is separate from the user receiving the OTP. Each user needs a unique real email on their account. Empty and demo `.test` addresses are blocked without a password-only fallback. Bootstrap an existing account from a trusted administrator shell using `python manage.py set_login_email admin your-real-email@company.com`. The command records an audit event but sends no email. Then sign in normally to receive a code.
- On a fresh checkout, email defaults to the **console backend** for development. Copy `.env.example` to `.env` and configure real delivery. Settings now load ignored local `.env`; process environment variables take precedence. Implicit SMTP SSL uses `EMAIL_PORT=465`, `EMAIL_USE_SSL=1` and `EMAIL_USE_TLS=0`. Actual delivery depends on ignored local or deployment configuration; credentials are never committed. Never expose development terminals, OTPs or reset links publicly. In development only, `EMAIL_OTP_ENABLED=0` explicitly disables the second step; production deployments should keep it enabled.
- Role permissions are separate for Sales and Purchase: View, Create, Submit, Approve, Post and Cancel. Stock export is separately permissioned. Navigation, dashboard records, action buttons, views and posting services follow these permissions. Legacy generic order grants no longer grant Sales/Purchase access.
- Default roles: Operations maker, Operations approver, Sales executive, Sales manager, Purchase officer, Warehouse operator, Production operator, Quality manager and Internal auditor. `setup_roles` creates missing presets without replacing edits; `setup_roles --reset` explicitly restores all named presets. On upgrade from v0.1, review and migrate legacy groups with this command or the role matrix. New schema migration alone does not rewrite existing roles.
- **Administration** (super administrators): **Users** (list with search and role/location/status filters; add, view and edit; disable or enable instead of delete so history is kept; send a password reset link or set a new password; sign a user out everywhere; see their devices, access and activity), **Roles & permissions** (list, view matrix and members, create, edit, duplicate, delete when unassigned), **Organisation setup** and **System settings** (read-only health of email delivery, sign-in security, sessions, password policy and server, with a *Send test email* button). Every administrative action is audited.
- Messages after any action appear as toast notifications (success, error, warning, info) that close automatically after 3 seconds.
- Only a super administrator can manage roles, users and site assignments, including in Django admin. Ordinary team accounts cannot grant staff/superuser flags. Multiple roles and direct grants combine; separately managed permissions are disclosed and preserved in the role editor. Site assignments constrain operational documents, while products/partners are shared internal masters.
- **My account** (`/accounts/profile/`) has four tabs:
  - **Overview:** profile, security summary, emergency contacts, a per-module "what I can access" summary from the role matrix, and recent activity.
  - **Security:** change password with a strength meter; password age is tracked (reminder after 90 days); two-step status; every signed-in device with browser, IP and sign-in time, which can be signed out one at a time or all together. Older untracked sessions are grouped.
  - **Emergency contacts:** full add/edit/delete, up to 5, one primary, visible only to the owner.
  - **Activity:** the user's own audit history with filters and pagination.
- **Edit profile:** name, mobile, designation, department, and a WhatsApp-style profile photo (camera or upload, circular crop and zoom, view, remove with undo; resized to 512×512 in the browser and shown in the app header). Email, roles and sites remain administrator-managed.
- Authentication pages are mobile-first and tested from 320px phones to 2560px desktops; on desktop the sign-in page fits one screen without scrolling. The team directory stacks into cards on phones.
- Passwords must be at least 10 characters (plus Django similarity, common-password and numeric checks).
- Sign-in/out, password changes/resets, role edits and team access changes are audited. Security events without a site are visible to super administrators; ordinary audit views remain scoped to assigned sites. Disabling a user and changing their roles/sites takes effect on their next request.

## Organisation setup

Super administrators (and any role granted **Organisation setup → View/Edit** in the role matrix) manage the company profile at `/organisation/`:

- **Company identity:** legal and trade name, company type, date of incorporation, sidebar name/subtitle and tagline.
- **Branding:** full logo and square icon (PNG, JPG or WebP up to 1 MB; checked by file content, SVG rejected). Stored in the database and served from `/brand/logo/` and `/brand/icon/`, so every user sees them in the sidebar, phone header, sign-in page and browser tab with no media-server setup. The built-in Sistech logo is used until one is uploaded.
- **Registered office** with Indian state list (GST state codes) and PIN code.
- **Tax and statutory:** GSTIN (cross-checked against PAN and state code), PAN, TAN, CIN/LLPIN, Udyam and IEC, each format-validated.
- **Business and licences:** cement / TMT business lines, BIS licence numbers, financial-year start month.
- **Bank details** for invoices (IFSC and account number validated) and **contact and authorised signatory**.

- **GST settings** (registration type, e-invoicing, e-way bill), **standard cement bag weight** (pre-filled on new products), customer care / WhatsApp numbers, and default **terms & conditions** and document footer text.
- **Company documents** tab (`/organisation/documents/`): upload GST certificate, PAN, incorporation, Udyam, IEC, BIS licences (cement / TMT), ISO, factory licence, pollution consent (CTE/CTO), mining lease, explosives licence, fire NOC, legal metrology, cancelled cheque, insurance and other files (PDF, PNG, JPG or WebP up to 5 MB, checked by content). Each has number, plant (or company-wide), issue and expiry dates; expired and expiring-within-30-days counts and filters are shown. Files are served only to users with Organisation setup access; uploads and deletions are audited.

Changes are audited. Plant-level addresses, GST registrations and factory licences belong to Plants & depots. Invoice printing that uses these details arrives with the Finance module.

## Products & materials

`/products/` lists cement, **TMT bars**, raw materials, packaging, fuel and spares with category tabs, search, stock and GST. Each product has a detail page (specification, stock & tax, usage, stock by location, recent movements), and can be added, edited, duplicated (e.g. another TMT size), deactivated (hidden from new orders and production) or, if never used, deleted by a super administrator.

- **Cement:** grade (OPC 33/43/53, PPC, PSC, PCC), bag weight; IS standard and HSN 2523 filled automatically.
- **TMT:** grade (Fe 415–Fe 600, incl. D grades), bar size 8–32 mm, weight per metre (theoretical d²/162 when empty), bar length, bars per bundle and bundle weight; IS 1786 and HSN 7214 filled automatically.
- GST rate is stored per product (confirm rates with your accountant). Unit, bag weight and category lock once a product has transactions.
- **Add standard catalogue** creates OPC 43/53, PPC and PSC 50 kg bags and TMT Fe 500D/550D in 8–32 mm, skipping SKU codes that already exist.

## Plants & depots

`/sites/` shows each location as a card (type tabs, search, licence-expiry badges). A location records its facility (integrated cement plant, grinding unit, packing plant, TMT rolling mill, steel melting shop, depot or warehouse), address with state and PIN, **plant GSTIN** (checked against its state and the company PAN), manager, contacts and installed capacity. The detail page shows people with access, licences and documents (factory licence, CTO, BIS, NOC — reusing company documents with expiry tracking), stock at that location and recent activity. Locations can be deactivated (hidden from new orders, production and stock entries) or, if never used, deleted by a super administrator. Non-administrators see only their assigned locations and keep access to locations they create.

## Dealers & suppliers

`/partners/` covers customers (dealer, distributor, retailer, institutional / project buyer) and vendors (supplier, transporter) with group tabs, type filter and search. Each partner records contact person, phones, email, **GSTIN and PAN** (PAN taken from the GSTIN when empty; state checked), billing and delivery address, territory, **credit limit, payment terms and security deposit**, and bank details (account masked on screen). The detail page shows the **credit position** (approved + completed sales orders against the limit; invoices, receipts, credit notes and uninvoiced order commitments feed credit exposure), recent orders, KYC documents (GST, PAN, cancelled cheque, agreement, vehicle RC; PDF or image up to 5 MB) and a shortcut to a new order. Sales orders accept any customer type; purchase orders accept suppliers. The partner type locks once used; partners referenced by orders or CRM cannot be deleted. New customers are created through reviewed CRM onboarding; this master form creates vendors. Customer identity, bank and credit changes use a reviewed amendment.

## Dealer CRM and onboarding

**Sales → Dealer CRM** (`/crm/`) now includes an owner/site-scoped pipeline, calls/visits and follow-ups, loss/reopen reasons, KYC evidence versions, independent KYC → finance → activation approvals, requested/approved credit and terms, returned/rejected applications, retained review snapshots and amendments to existing customers. Monthly salesperson/site targets and performance drill down to source invoices, credit notes, current receipt allocations and new dealer activations. Responsive screens share local Poppins and Sistech blue/gold branding.

See [CRM workflow, access and reporting definitions](docs/CRM.md). Migration `0029` preserves existing partners and history. `setup_roles` creates missing presets, including Sales manager; **existing customized Sales executive/Finance controller groups require explicit new CRM grants in the role matrix**. Policy defaults to PAN and agreement evidence, with conditional GST/bank evidence. Reviews are manual. The territory/beat module is now separate; the unified project pipeline is implemented separately; broader commission rules remain pending.

## Schemes & incentives — rule and calculation stage

**Sales → Schemes & incentives** (`/schemes/`) includes site-scoped, versioned scheme rules; product/customer/type/district/territory eligibility; percentage slabs and dealer caps; independent approval; and retained dealer-wise calculation previews. Net taxable sales exclude GST and deduct related credit notes through the calculation date. An optional fully settled mode checks current whole-invoice allocations. Retained source evidence, current-source drift checks, private JSON and audited CSV exports support review.

See [Scheme rules and calculation definitions](docs/SCHEMES.md). These are **previews, not accrued or paid rewards**. Payout approvals, accounting, post-payout reversals, quantity schemes and campaign exclusions remain pending. Upgrade migration `0030` adds tables without changing existing business records. Existing role groups need explicit scheme/calculation permissions in the role matrix.

## Masons & contractors (influencer network)

`/influencers/` (Sales → Masons & contractors) records masons/mistris, contractors, site engineers, architects and builders: mobile (normalised to 10 digits and **unique — duplicates are blocked with a link to the existing record**), district / tehsil / village (spelling normalised so reports group correctly), main dealer plus other dealers, specialisation, experience, monthly cement bags and TMT, current brand, and payout KYC (only the last 4 Aadhaar digits, PAN, UPI). Monthly bags set the tier (Bronze < 100 ≤ Silver < 400 ≤ Gold < 1,000 ≤ Platinum).

- **District-wise** (`/influencers/districts/`): masons, contractors, others, dealers located and linked, bags/month, Sistech share, open leads, and coverage gaps (dealer but no masons, masons but no dealer, people not linked, low share).
- **Dealer-wise** (`/influencers/dealers/`): the people behind each dealer, potential volume and Sistech share, dealers with nobody linked; each dealer's detail page also lists its masons and contractors.
- **Activity**: meets, site visits, calls, samples, gifts, and **site referrals / projects** with expected volume and an open → converted / lost status.
- **CSV import** with a downloadable template (type aliases like Mistri/Thekedar, state codes like MP, dealer codes), duplicate and per-row error report; **CSV export** behind its own permission (audited).
- Permissions: `view/add/change/export_influencer` in the role matrix; the Sales executive preset can view, add and edit. `manage.py seed_influencers` adds fictional demo records locally.

## Price list, numbering & GST on orders (Step 2a)

- **Price list** (`/prices/`, Sales → Price list): selling price per product before GST, optionally narrowed to a plant/depot, buyer district, buyer type or one dealer, with quantity slabs and validity dates. The most specific price wins (dealer > buyer type > district > plant > standard), then the highest slab reached. Overlapping prices for the same scope are refused. A price already used on orders is never edited — **Revise** creates a new version from a date and ends the old one the day before. Includes a price checker and a warning for finished products with no standard price.
- **Number series** per document type, plant and financial year (Organisation's FY start month): `SOPLT-/26-27/00001` for orders; tax-invoice series fit GST's 16-character limit and restart each FY. Allocation is row-locked.
- **Orders** now record place of supply, ship-to, freight terms and customer reference. Leaving the rate empty uses the list price; each line snapshots list price, price rule, GST rate and HSN. CGST + SGST or IGST follows plant state vs place of supply (supplier state vs plant state on purchases); totals round to the rupee with amount in words. Drafts can be edited. The detail page shows GST breakup, workflow steps and pre-approval checks: below-list-price lines, credit limit including GST, stock free after reservations, and B2C (no GSTIN) buyers. Credit exposure now includes GST.

## GST tax invoice (Step 2b)

A dispatched sales order gets **one tax invoice** (Finance → Tax invoices, or the order page). Posting checks the plant/company GSTIN, plant state and place of supply, numbers the invoice from the plant's FY series (≤ 16 characters), and **freezes** seller, buyer, ship-to, place of supply, every line (HSN, unit, rate, GST split) and totals — later master changes never alter it. Transport details (vehicle no. validated, transporter, LR, 12-digit e-way bill) print on it; a warning appears above ₹50,000 without an e-way bill. Due date = invoice date + the partner's payment terms. The invoice page is an **A4 print / save-as-PDF** layout (Original / Duplicate / Triplicate copy label, logo, GSTINs, HSN summary, amount and GST in words, bank details, terms, signatory). The register filters B2B/B2C, plant, dates and overdue, shows taxable/GST/value totals, lists orders ready to invoice and exports **one row per invoice × GST rate** for GSTR-1 (`export_invoice` permission, audited). Posted invoices cannot be edited; corrections come with credit notes (Step 2c). E-invoice IRN and e-way bill generation through a GSP are Step 11.

## Receipts, credit notes, ledger & ageing (Step 2c)

- **Receipts** (Finance → Receipts): NEFT/RTGS/IMPS, UPI, cheque, DD, cash; reference required for bank modes and checked for duplicates; cheque/DD date required; future dates refused; **cash of ₹2 lakh or more from one person in a day is blocked** (Income-tax s.269ST). Each receipt settles open invoices **oldest due date first**; the rest stays as an advance and settles the next invoice automatically. Cheques/DDs can be marked **bounced** (`bounce_receipt`), which reverses their settlements and shows a debit on the ledger.
- **Credit notes** from the invoice page: rate difference, goods returned, damage/short, scheme, other. GST reverses at the invoice's rates and supply type; value and quantity are capped by what is still creditable on each invoice line; "goods returned" posts the quantity back to stock (`Sales return`) using the original dispatch value when that history is available. Browser retry keys prevent duplicate receipts and credit notes; reusing a key with changed details is refused. Numbered per plant and FY within 16 characters, printable like the invoice, applied first to their own invoice.
- Company-wide receipt, customer-ledger and ageing screens require **Company-wide finance access** in addition to their module action permissions. Operational site assignment alone does not grant access to all collections.
- **Customer ledger** (from the dealer page): opening balance, invoices, receipts, bounces and credit notes with running balance, date filter and CSV; ageing (not due, 1–30, 31–60, 61–90, 90+) with open invoices. **Outstanding & ageing** lists every customer with buckets, advances held and CSV export.
- **Credit control** now uses the ledger: exposure = invoices − receipts − credit notes + approved/dispatched orders not yet invoiced (incl. GST). **Approval is blocked while any invoice is past due** or when the limit would be exceeded; the order page warns beforehand. The dealer page shows ledger balance, pipeline and overdue.

## Gate, weighbridge & dispatch (Step 3a)

Turn on **Gate & weighbridge dispatch** for a plant (Masters → Plants & depots → Dispatch settings) and set the stock-posting event (loading complete or gate-out), weight tolerance %, scale ID and loading bays. Sales orders at that plant then leave only through trucks (Logistics → Gate & dispatch); direct "dispatch & post stock" is blocked there.

- **Vehicles & drivers**: registration (validated, BH series supported), type, capacity, owner/transporter, RC / insurance / permit / fitness / PUC validity, blacklist; drivers with licence and validity. Expired or missing documents, blacklisted vehicles, a truck already on another trip, or an expired licence block planning and gate-in.
- **Truck flow** (SRS §4.4): plan truck against an approved order (partial quantities, capacity check, daily token) → gate-in with a 7-point security checklist → **tare** → loading at a bay → loading complete with actual bags/MT, seal, team, torn bags → **gross** → net vs loaded quantity (SKU bag weight) within the plant tolerance and vehicle capacity → **supervisor exception approval by a different person** → tax invoice for exactly what the truck carries (vehicle, transporter, LR, e-way bill printed) → gate-out → POD with receiver, shortage/damage and signed copy upload.
- **Weighments are immutable**: manual entry needs a reason; a reweigh adds a new linked reading with a reason and the original stays visible (struck through) on screen and slip. Gross must exceed tare; tare far from the vehicle's usual tare needs a reason.
- **Stock posts once** per dispatch line at the configured event (unique source id); cancelling a loaded truck puts stock back. Orders move Approved → Part dispatched → Completed automatically; **short-close** ends a part-dispatched order. One order can have many trucks and invoices.
- **Segregated roles**: Gate security, Weighbridge operator, Loading supervisor, Logistics manager presets; gate cannot weigh, weighbridge cannot run the gate, the weigher/loader cannot approve their own exception. Board by stage with exceptions and POD pending; printable **weighment slip** and **gate pass**.
- Weighbridge hardware integration is Step 11.

## Freight (Step 3b)

- **Freight rates** (Logistics → Freight rates): lane = plant → buyer district, optionally for one transporter and/or vehicle type; per MT (with minimum chargeable MT) or per trip; detention per day, unloading charge, distance, validity. Overlapping rates for the same lane are refused; a rate already used on trips can only be ended.
- At **gate-out** each trip freezes who pays (customer for ex-works orders or customer-owned trucks, otherwise Sistech) and the **contracted freight** for its net weight, so later rate changes never alter past trips.
- **Freight bills**: enter the transporter's bill against their unbilled trips. Per trip, payable = claimed freight capped at contract + extras allowed up to (detention days × lane detention + unloading) − **shortage/damage recovery** from the POD at invoice value; minus advance already paid. Claims above contract are shown as variance. Duplicate bill numbers are refused. A **different user** approves (a note is required when the claim exceeds contract) or rejects (which frees the trips for a corrected bill). Approved bills post to transporter payables and can be settled through Finance → Payments. Consolidated freight now supports routed/direct or dated delegated independent review; rejected bills retain their trip/amount decision evidence while releasing trips for correction. Freight entry validates finite paise amounts, whole detention days and aggregate capacity against locked persisted trips. Pending approvals reject changed POD/recovery calculations and stale review forms; corrected claims preserve the rejected evidence. See [freight approval controls](docs/FREIGHT_APPROVALS.md).

## Purchase requests, RFQ & PO approval (Step 4a)

- **Purchase requests** (Procurement → Purchase requests): plant, needed-by date, priority, source (manual, reorder level, production plan, maintenance) and purpose; items with optional estimated rate and specification. Stock at the time of request is recorded. Submit → a **different user** approves or rejects (reason required). Requests close automatically when fully ordered and reopen if a PO is cancelled.
- **Reorder suggestions**: items below their reorder level per plant after counting open POs and pending requests; suggested quantity is the product's reorder quantity or the shortfall. Tick and raise draft requests in one step.
- **RFQ & quote comparison**: from an approved request, invite suppliers for the pending quantity. Record each quote (rate and GST per item, freight, delivery days, credit days, validity). Quotes are ranked L1, L2… on **landed cost** (rate + supplier freight spread by value), then delivery time, then credit days, with each supplier's past acceptance % beside them. Expired quotes cannot be awarded; awarding anyone other than L1 needs a reason.
- **Award** raises a draft PO linked line by line to the request, with supplier freight added into the rate (part of the value of supply under GST), payment terms, over-receipt tolerance and delivery terms. **Direct PO** (single source / rate contract / breakdown) is allowed from an approved request with a mandatory reason shown to the approver.
- **PO controls**: quantities can never exceed what the request approved (drafts count too); zero rates are refused; the approver must differ from the creator; POs above the **PO approval limit** (Organisation setup → Purchase controls, default ₹5,00,000 incl. GST) need the *High-value PO approval* permission (new *Purchase head* role). Roles: *Purchase officer*, *Purchase head*, *Store requester*.

## Inbound gate, weighment & GRN (Step 4b)

- **Goods receipt** (Procurement → Goods receipt): board of trucks inside, material on quality hold, approved POs expected from suppliers and posted receipts.
- **Gate-in** against an approved PO: vehicle, driver, transporter, supplier invoice/challan number and date, e-way bill, optional photo of truck or challan (PDF/PNG/JPEG/WebP ≤ 5 MB), and the challan quantity per item. A challan number is accepted once per supplier; a vehicle cannot be inside twice.
- **Weighbridge** (plants with *Gate & weighbridge* on): gross when the loaded truck arrives, tare after unloading. Readings are immutable; manual entry and every reweigh need a reason and keep the original. Locations without a weighbridge count at unloading.
- **GRN**: per item received = accepted + rejected + damaged + quality hold; short / excess against the challan is worked out. Received MT/KG must match the weighbridge net within the plant tolerance (a single weight item is pre-filled from net). Accepted + hold cannot exceed PO quantity + its over-receipt tolerance — the excess is rejected. Rejected/damaged need a reason; a challan variance beyond tolerance needs a reason. Only accepted quantity enters stock (once, unique source per line). The PO moves to *Part received* / *Completed*; part-received POs can be short-closed but not cancelled. The printable **GRN** values accepted quantity at the PO rate.
- **Quality hold** (FR-PUR-007): held quantity stays out of stock until a quality user — not the GRN poster — accepts and/or rejects it with the lab result. The one-step "receive & post" for purchases is retired; all purchases go through GRN. Roles: *Gate security* (gate-in), *Weighbridge operator*, *Warehouse operator* (post GRN), *Quality manager* (release).

## Supplier invoices, three-way match & debit notes (Step 4c)

- **Supplier invoices** (Finance → Supplier invoices): enter the supplier's invoice number, date, GSTIN, taxable value, GST and total, and the billed quantity / rate / GST % against received GRN lines (one plant per invoice). Live totals help catch typing mistakes.
- **Three-way match** per line: billed quantity ≤ accepted GRN quantity not yet billed (+ invoice quantity tolerance), billed rate ≤ PO rate (+ rate tolerance), GST % = PO GST %. The header must add up to the lines (₹1 round-off) and the GSTIN must be the supplier's. Tolerances are in Organisation setup → Purchase controls (default 0%). Clean invoices are **Matched** and payable with a due date from the PO credit days; others go to the **exception queue**.
- **Duplicate check**: same supplier + invoice number (ignoring case, spaces and punctuation), or same supplier + GSTIN + date + amount, is refused.
- **Exception decision** by a different user (*Finance controller*), with a reason: pay as billed, pay the matched value (the difference becomes a **debit note** automatically), or reject (the quantity becomes billable again).
- **Debit notes** from a posted GRN: *return to supplier* takes accepted stock out (stock movement "Return to supplier") and is valued only for quantity already billed, so nothing is claimed twice; other reasons are value claims. Printable debit note.
- **Supplier balances**: approved invoices − debit notes, with past-due amounts. Payments and returned-payment reversals are available in Finance → Payments. Roles: *Accounts payable*, *Finance controller*.

## Inventory depth (Step 5)

- **Stock states**: available, damaged and blocked are real balances per location and item; reserved (open approved sales orders), quality hold (GRN hold and production awaiting release) and in transit (dispatched transfers) are derived. The **Inventory** page shows available, reserved, **free** (available − reserved), quality hold, damaged, in transit, MT equivalent for bags and value, with filters for below-reorder, over-committed and damaged.
- **Valuation**: weighted-average cost per location and item. GRNs bring stock in at the PO rate, opening stock can carry a rate, transfers move at the source cost, and every movement keeps its unit, rate and resulting balance (the **stock card**). Currency values are stored separately from rounded unit rates, so large quantities, partial issues, production, packing and transfers preserve every paisa. Legacy stock without cost stays unvalued; a new receipt does not silently revalue it. Existing history is preserved on upgrade and needs opening-balance review.
- **Transfers** between plants and depots: request → approval by a different user → dispatch (vehicle, LR, e-way bill; stock leaves the source and is in transit) → receipt by someone other than the dispatcher (good and damaged counted separately). Shortage or damage opens a **discrepancy** that a third person resolves; transit loss is shown at cost and transit damage creates a damage report.
- **Damaged stock**: reason (torn, wet, leaking, hardened, rusted…), location, responsible person and photo. The quantity leaves available at once; a different user decides how much is recovered (back to available) and how much is scrapped.
- **Stock counts**: cycle or annual, by location and optionally category, blind by default. System quantity is frozen at start; counters enter quantities (save as they go), submit, and a different user reviews the variance at cost, sends chosen items for recount, and approves — each variance is posted as a count adjustment against today's stock, so sales during the count are not lost.
- **Ageing & slow-moving**: stock value by age bucket (0–30, 31–60, 61–90, 90+ days since last receipt), days idle since the last issue, slow-moving after 30/60/90/180 days, and flags for above maximum / below reorder. Products now carry reorder quantity and maximum stock.

## Production & quality (Step 6)

- **Recipes & BOM**: material per unit of output with tolerance and expected yield, versioned; a different user approves; effective dates determine the version selected for each planned batch. A future version does not prematurely replace today’s recipe; each batch keeps the version it used.
- **Process orders**: plant, product, planned output, shift, line/mill, automatic batch number. **Material issue** from available stock at average cost with source silo and optional receipt lot (GRN). **Completion** records good output and scrap, compares issued material with the recipe standard (outside tolerance needs an explanation) and fixes the batch's **actual cost per unit**. Output enters stock only on quality release, at that cost.
- **Quality lab**: IS-standard specifications created by `python manage.py seed_quality_specs` (IS 269 OPC 33/43/53, IS 1489-1 PPC, IS 455 PSC, IS 16415 PCC, IS 1786 Fe 415…600) — fineness, setting times, soundness, chemistry, 3/7/28-day strength; yield, UTS, UTS/YS, elongation, C/S/P, bend. Results are checked against limits automatically and never edited; a retest needs a reason and keeps the first value. Equipment with overdue calibration cannot be used. Release needs every release parameter passing and a quality user who neither created nor completed the batch; out-of-spec batches can be rejected or released under deviation with justification. A failing result after release (e.g. 28-day strength) raises a quality alert.
- **COA / mill test certificate** per released batch (optionally addressed to a customer); results still to come show their due date.
- **Batch traceability**: loading records the batch on each dispatch line; the trace page shows raw-material lots and issues → QC results → packing → trucks → invoices → customers.
- **Shift log**: running hours, downtime minutes with reason, meter readings, power kWh (kWh per unit), output, crew and supervisor — one entry per shift and line.
- **Packing**: bulk issued by silo meter vs bags × bag weight + spillage; a difference above 0.5 % needs a reason. Bulk and empty bags are consumed and bags enter stock at their combined cost. Roles: *Production head*, *Production operator*, *Quality manager*.

## Accounting & treasury (Step 7 — working implementation)

`/accounts-ledger/` provides journals, chart of accounts, manual vouchers with independent approval, trial balance, profit & loss, balance sheet, account ledger and cash flow. Document services automatically post balanced, source-keyed entries for stock movements, invoices, receipts, credit/debit notes, supplier invoices and freight bills. Retrying a source does not create a second voucher. Closed months reject posting; application corrections create linked reversals.

- **Manual journal correction:** request a reversal with date/reason, then a different qualified reviewer approves before any posting. Requester and original voucher maker cannot approve directly or by proxy. Approved corrections create one linked balanced reversal; rejected/cancelled requests retain their evidence. See [manual reversal controls](docs/JOURNAL_REVERSALS.md).

- **Payments:** proposals reserve approved supplier/freight bills or assets bought on credit; debit notes reduce the payment. Another user approves and the maker cannot release it. Release records the bank reference and posts the payment; a bank return reverses it and reopens the allocations. Beneficiary name/account/IFSC are frozen at proposal; a change requires cancellation and fresh approval. The bank CSV uses the snapshot. This records bank-portal transactions; it does not transfer money.
- **Bank reconciliation:** atomic CSV import, duplicate-row checks, permissioned matching/unmatching with audit history, unique exact-reference auto-matching and manual resolution. Historical reports keep entries matched after the report date outstanding.
- **Fixed assets:** register, supplier-credit or bank funding, SLM/WDV monthly depreciation, residual-value cap, one run per asset/month, chronological posting and disposal with gain/loss. Credit purchases appear in supplier payment proposals. Policy is a simplified full-month calculation, not a statutory depreciation calculator.
- **GST summary:** outward/inward tax, credit/debit notes and HSN export; quantities remain separate by HSN, tax rate and UOM. These are reconciliation reports, not filed returns or an eligibility decision for input tax credit.
- **Month-end:** historical control balances and missing source postings are checked at the cutoff date, including later cheque bounces/payment returns. An accountant records bank closing balances/references and tax, stock and bank review evidence; another approver closes the month against that exact snapshot. Changed books invalidate the review. A closed cutoff blocks earlier posting and bank-match changes; reopening requires a reason and preserves past reviews.
- **Year-end:** after twelve closed months, an independent approval posts income/expense transfers to retained earnings by journal site. P&L excludes carry-forward entries. Independent reopening creates linked reversing entries; later closed years must be reopened first. Review evidence is retained across revisions.
- **Navigation:** finance links wrap in balanced desktop rows and use an expandable mobile menu. Voucher filters have visible labels and adapt to the available space, including 320px phones. Journal details link to supported source documents when the user has the required permission.
- **Access:** this central workspace requires **Company-wide finance access** plus the specific view/create/approve/post permission. It is deliberately separate from operational site assignments. New Accountant, Finance controller and Internal auditor presets include the scope; existing customised groups must be explicitly granted it through Roles & permissions. `setup_roles` preserves existing role edits. Granting the scope alone grants no transaction action.

See [Finance operations and limitations](docs/FINANCE.md) for setup, reconciliation and verification. Finance and business owners must validate the chart/posting map and sign UAT before operational use.

## Manufacturing partners & sourcing (asset-light model)

SISTECH cement and TMT are made by manufacturing partners (sistech.co.in): Abhiraj Cement and Central Cement Industries (Simga, Chhattisgarh), Rajat Cement and Pioneer Industries (Dhar, Madhya Pradesh), Himalaya Height Cement (Kaimur, Bihar) and Raigarh Ispat for TMT. `python manage.py seed_sistech` loads the head-office profile (Apollo Premier, Vijay Nagar, Indore), these partners and their plants with published capacities, and the SISTECH range (OPC 53 / PPC / PSC 50 kg bags, TMT Fe 550D 8–32 mm) — filling blanks only. Grades, bag sizes, GST rates and plant GSTINs must be confirmed by Sistech.

- A supplier can be marked **manufacturing partner** and set as the operator of a plant (Plants & depots → Operated by).
- **Supply rates** (Procurement → Manufacturing partners): rate per product per partner plant, monthly commitment, agreement reference and validity; a different user approves, and the new rate ends the previous one. POs to a partner plant take the contract rate when no rate is typed, are refused above it, and must be raised on the plant's operator.
- **Sourcing advisor**: for a product, quantity and dealer (or district), ranks plants on landed cost = supply rate + contracted freight per unit, with free stock and this month's capacity use.
- **Partner scorecard**: this month's receipts vs commitment, quality acceptance, on-time receipts, open PO quantity and receipts above contract rate (last three months).

## Scheme entitlements & payouts (Step 8b stage 2)

- From a retained calculation covering the **whole scheme period**, prepare dealer entitlements (Schemes & incentives → Entitlements & payouts). Sources are re-checked: if invoices, returns or receipts changed after the calculation, calculate again.
- **Earn once**: each batch records only the difference from what is already approved for that dealer and scheme version, so a recalculation after returns produces a recovery, never a second earning.
- A user who neither calculated nor prepared the batch approves it; approval accrues Dr *Scheme discounts & dealer incentives* (contra revenue) / Cr *Scheme incentives payable* per dealer.
- **Payouts** take a dealer's open entitlements net of recoveries: as a credit to the dealer account (reduces outstanding and settles invoices like a credit note) or by bank transfer with UTR; a different user approves; cancelling frees the entitlements.
- **Dealer scheme statement**: earned, recovered, paid, pending approval and balance per scheme version.

## Star programmes (Star Dealer / Star Engineer / Star Mason & Contractor)

- **Influencer usage**: SISTECH bags a mason, engineer or contractor bought from a dealer, with the dealer's bill number (one entry per bill per person). Only usage verified by a second person counts.
- **Programme year** per audience with national, state and district awards: winners per area, minimum volume and reward (defaults from sistech.co.in — domestic couple trip, international couple trip, Grand Champion Award). Dealers are measured in net MT invoiced (returns deducted); influencers in verified bags. Dealers with an invoice overdue beyond the programme's limit are not eligible.
- **Ranking** goes national → state → district; each participant gets only the highest award reached. A different user publishes the winners; rewards are then marked as given with details. A live leaderboard shows the top 25 during the year.

## Quotations (Step 8c)

- **Sales → Quotations**: price offer to a customer or a CRM prospect from a supplying plant, with place of supply, freight, delivery and payment terms, validity and GST (CGST + SGST or IGST). Leaving the rate empty quotes the price-list rate.
- An offered rate **below the price list** needs approval by a different user (price exception) before the quotation can be sent; at list price it is ready straight away.
- **Print / PDF** on the company letterhead and **Share on WhatsApp** (summary with items, total and validity to the customer's number).
- A sent quotation is never edited — **New revision** copies it as rev 2, 3… and marks the old one revised. Accepting an expired quotation is refused.
- An accepted quotation for a registered customer becomes a **draft sales order** in one click (prospects must finish dealer onboarding first); the order still goes through credit and approval.

## Complaints & CAPA (Step 8d)

- **Sales → Complaints & CAPA**: log a complaint for a customer against the invoice; the truck and the cement batch are linked from it (so quality can trace and issue the COA). Type sets the resolve-by date (quality 7 days, short / damage 3, delay 2, billing / other 5) and late complaints are flagged.
- An owner records the **investigation findings**; a user who neither logged nor investigated **decides** — accept, partly accept (quantity cannot exceed the claim) or reject — and the settlement: credit note on that invoice, replacement order, or none.
- **Closure** needs the settlement evidence linked (the credit note on the same invoice, or a sales order for the customer). Quality complaints close only when every **CAPA** (root cause, containment, corrective and preventive action, owner, due date) is implemented and verified effective by someone other than its owner — or with a written reason why no CAPA is needed.

## Sales order controls (Step 8e — SRS §5.2 / §5.11)
- **Order list** (Sales / Purchase orders): approval-pending, to-dispatch, late and on-hold counts; filter by status, plant,
  dates and search; dispatch progress per order; urgent orders and earliest requested dates first.
- **Order terms**: requested date, priority, ship-to, freight terms, unloading by, delivery instructions.
- **Submission** checks the customer and rates and flags a possible duplicate (same customer, plant and items within 24 h).
- **Approval** by a different user records the credit, price and stock position on the order:
  - overdue / credit-limit breach → only *Sales credit override* holders may approve, with a reason and an expiry (≤ 30 days);
    planning a truck re-checks credit once the override has expired;
  - below list price → needs *Sales below list price* authority;
  - not enough free stock (available − other open orders) → approved as a backorder with a reason, or refused at plants set to
    *Approve sales only against free stock (ATP)* (Plants & depots → Dispatch settings).
- **Hold / release** with reason (no truck can be planned while on hold), **revision** after approval (old version kept as
  *Revised*, new draft `-R2` re-approved), **cancel** and **short-close** require a reason.
- **Fulfilment** per line: ordered, truck planned, dispatched, invoiced, delivered, balance; stage Draft → Approval pending →
  Approved → Dispatch planned / Part dispatched → Dispatched → Invoiced → Delivered (or Closed).

## Sales commission (FR-INC-004 / FR-INC-008)
- **Sales → Sales commission**: plans for sales staff on net sales (excl. GST, after credit notes), collections against their
  invoices, or ₹ per net MT; optional plant and TDS rate (only when the tax advisor confirms it applies). Attribution = the
  person who created the sales order. Plans are approved by a different user.
- **Runs** (company-finance scope) are sequential per plan and earn-once: cumulative commission since the plan start minus
  what earlier runs gave, so returns after a payout are recovered automatically. Approval by someone other than the
  calculator or a beneficiary posts Dr Sales commission / Cr Commission payable (and TDS payable).
- **My commission** (account menu) shows each sales person only their own lines.

## Cost centres & budgets (FR-FIN-001 / FR-FIN-015)
- **Accounts & ledgers → Cost centres**: departments, plants or projects; journal-voucher lines can carry one (reversals keep it).
- **Budgets**: one approved version per financial year, by income/expense account × cost centre × month; grid entry or CSV
  import/export (account code, cost centre code, Apr … Mar). Draft → submitted → approved by a different user; a new
  approved version supersedes the old one, which is kept.
- **Budget vs actual**: budget for months to date against posted entries, by cost centre and plant, with favourable/adverse
  variance and drill-down to the account ledger. Roles: Accountant prepares, Finance controller approves.

## Collections desk (FR-AR-007)
- **Finance → Collections desk**: today's chase list — payment promises due or broken, follow-ups due, open disputes and
  overdue customers with no contact in 7 days. Log calls, visits, reminders, promises (amount + date) and disputes (reason).
- A promise is **kept** automatically when posted receipts from the promise date up to the promised date reach the amount,
  **broken** when the date passes. Promises due and follow-ups due appear in the owner's My work bell; the credit dashboard
  shows promises kept %, due/broken and open disputes.

## Dealer security deposits (FR-AR-008)
- **Finance → Security deposits**: refundable deposits in their own ledger (GL control account 2340, never netted into trade
  receivables). Receipts post on entry (Dr Bank / Cr Dealer security deposits); refunds need a reason, cannot exceed the
  deposit held, are blocked while the dealer has overdue invoices unless the reason records the settlement, and are approved
  by a different user with recent identity confirmation. The trial-balance subledger check includes deposits.

## Bins & locations (FR-INV-001)
- **Plant operations → Bins & locations** (one page per plant/depot): bins with contents, stock not yet put away, put-away
  and bin-to-bin moves, recent moves. The site stock ledger stays the only source of quantity and value; bins record where
  it sits. Whenever available stock leaves the site, bins are reduced automatically (largest holding first) so the bins
  never hold more than the site has. Batches stay traceable through production, dispatch lines and certificates.

## Quality sampling plan (FR-QC-001)
- **Quality lab → Sampling plan**: per product (and plant) the stage (incoming truck, in-process, finished batch, dispatch),
  frequency (every truck / batch / shift / day / week), parameters and sample size. **Samples due** lists trucks on quality
  hold, batches missing a planned parameter and periodic samples not yet recorded, each linked to where the result is entered.

## Maintenance
- **Plant operations → Maintenance** (one page): equipment register with criticality, breakdown / preventive / inspection jobs
  (report → start with technician → done with work, spares and production downtime → verified by someone other than the
  technician), preventive schedules every N days (open due jobs from the page or daily with
  `python manage.py open_due_maintenance --user <username>`), MTTR, MTBF and downtime on the page and the plant dashboard.

## Supply plan (FR-PRD-001, asset-light)
- **Procurement → Supply plan**: for the next N days per plant/depot and finished product — demand (larger of open approved
  orders and 30-day average sales × days), stock, transfers in transit, open POs/requests, reorder level and days of cover.
  Suggested source: the manufacturing partner with a current rate (and its remaining monthly commitment), own production
  when an approved recipe exists, otherwise buy/transfer. Tick shortfalls to raise draft purchase requests (source
  *Production plan*) with partner rates filled in. Nothing is ordered automatically.

## Trip exceptions (FR-LOG-015)
- On a truck in transit (dispatch page → Trip exceptions): report a **breakdown** or **delay** (resolved with a note), a
  **diversion** (new delivery point, approved by a different user; update the e-way bill Part-B with your GSP) or a
  **refused load**. Approving a refusal opens a customer return (RMA) for the trip quantity and marks the trip *Returned to
  origin*; stock and receivable are corrected only through the RMA inspection and credit note. Returned trips remain
  eligible for freight bills.

## TDS on vendor bills (FR-FIN-016)
- Set **TDS section and rate** on a supplier or transporter (Dealers & suppliers → Bank & TDS) only after your tax advisor
  confirms; parties without it are never touched.
- **Finance → TDS** (one page): open bills to deduct (base = taxable value for supplier invoices, approved payable for
  freight bills; rounded to the rupee, capped at what is due), monthly register, reversal before deposit, and challan entry
  per month and section. A deduction posts Dr trade payable / Cr TDS payable and lowers what the payment run offers; the
  challan posts Dr TDS payable / Cr bank. AP subledger checks (current and month-close) include TDS.

## Help & support tickets
- Any user raises a ticket from **Help & support** in the sidebar or *Get help / report a problem* in the account menu (the
  screen they were on is attached). Priority sets the target time: urgent 4 h, high 1 day, normal 3 days, low 5 days.
- The support desk (role **Support desk** / permission *Help & support desk → Approve*) sees all tickets, assigns them,
  replies or adds internal notes, and resolves with a resolution note. The user accepts and rates (1–5) or reopens within
  7 days. Unassigned / assigned tickets and answers waiting for the user appear in the My work bell and daily email.

## PDF documents & reports
- **View PDF / Download PDF** on tax invoices (original / duplicate / triplicate), credit notes, sales & purchase orders,
  quotations, receipts, customer statements, returns (RMA), GRNs, debit notes, payment vouchers, journal vouchers,
  commission statements, and on trial balance, P&L, balance sheet, outstanding & ageing and budget vs actual.
- One design for all (`erp/pdf.py`, ReportLab + local Poppins fonts): company logo and statutory IDs, document box, key facts,
  parties, item table with totals, amount in words, bank details, terms, signatures, page footer with generation time.
- Same permission and plant scope as the screen; every PDF download is written to the audit trail. Requires `reportlab`
  (in requirements).

## Dashboards, My work & reminders (Step 9a)
- **Home** (`/`) is role-based: the work waiting for you (only approvals you may give, never your own documents), headline
  numbers from each dashboard you may open, and *My sales* (orders you created, against your monthly target) for sales staff.
- **Dashboards** (`/dashboards/<area>/`): Management, Sales, Credit & collections, Stock, Dispatch, Partner supply, Plant,
  Quality, Finance, Dealer network, Schemes, Procurement and Audit & risk. Period filter (today, 7 days, month, last month, quarter, financial year, custom) and plant/depot
  filter; figures compare with the earlier period. Sales are net of credit notes; tonnage converts bags to MT by bag weight.
- **Drill-down** (`/dashboards/drill/<kind>/`): every figure opens the invoices, receipts, orders, trips, GRNs, batches or
  complaints behind it, with the same filters, and exports to CSV (filters, plants and generation time in the first row;
  every export is logged in the audit trail).
- **Report packs** (`/dashboards/report-packs/`): Management, Sales, Credit and Stock & dispatch Excel workbooks built from the
  dashboard engine with the user's own access; download now or subscribe daily / weekly / monthly. Schedule
  `python manage.py send_report_packs` once a day (requires `openpyxl`, in requirements).
- **KPI definitions** (`/dashboards/definitions/`): formula and scope of every number; each dashboard shows when it was
  generated and counts posted documents only.
- **Access**: operational figures follow your plant/depot access; collections, receivables, cash and P&L need the
  company-finance scope. The Management dashboard needs *Management dashboard → View* (new preset role **Management**).
- **My work bell** in the top bar refreshes every 2 minutes. **Daily email digest**: schedule
  `python manage.py send_reminders` once a day (e.g. 08:30). Set `ERP_BASE_URL` to the public ERP address for the links;
  `--dry-run` lists recipients without sending.

## Implemented workflows

- Responsive internal web ERP with local Poppins/Bootstrap, Sistech blue/yellow branding and The Webfix credit.
- Authentication, CSRF-protected forms, module/action permissions and operational site scope; central accounting requires explicit company-wide finance access.
- Sales/purchase drafts, independent approvals, credit/overdue controls, partial dispatch and short-close. Draft orders can be edited; approved revisions remain pending.
- Atomic stock movements, source-keyed posting, inventory states, valuation, transfers and cycle counts.
- Versioned recipes, production consumption/output/costing, quality results, disposition, COA and batch traceability.
- GST documents, collections, supplier/transporter payments and accounting statements linked through the central posting engine.
- Workflow and stock history, audit events and permissioned exports. Posted documents are corrected through supported reversals/adjustments.

Quantities retain each SKU's base unit and pack weight. Bag/MT equivalents are available, while versioned alternate-UOM transaction entry remains pending. Order details show GST; the separate posted tax invoice is the frozen invoice record.

## Unified project pipeline

**Sales → Project pipeline** (`/projects/`) unifies construction-site/buyer context, one-time influencer referral import, CRM references, activities, next actions and quotation/order attribution. Quoted/negotiation stages require sent/accepted offer evidence; won requires an independently approved matching order. Manager reopening, retained source snapshots and live-evidence warnings preserve the closing trail. Project-context quotation saves link atomically, while converted orders attach explicitly through existing approval controls.

Planning estimates/weights remain separate from actual net invoicing. Owner/site/team permissions, private CSV and My Work follow-ups are included. See [Project workflow and forecast definitions](docs/PROJECT_PIPELINE.md). Migration `0044` was applied locally after backup with recorded source-business counts unchanged. Existing customized groups need the new project grants. No legacy referrals or customer/site mappings were automatically migrated.

## Territories & beat plans

**Sales → Territories & visits** adds a site-scoped state/district/area hierarchy, dated dealer ownership, daily route drafts and independent approvals, visit/missed outcomes, linked CRM/order/complaint context, next-action tracking and owner/area coverage gaps. Approved route revisions retain customer and assignment snapshots. Reported collection promises need independent finance acceptance into the existing collections desk; no receipt or journal is created.

See [Territories and field workflow](docs/TERRITORIES_BEATS.md) for permissions, coverage definitions and limits. Migrations `0042–0043` were applied locally after backup with recorded existing business counts unchanged. Existing customized groups need explicit new field permissions; no territory/customer mapping or real route was guessed/seeded. GPS, recurring/optimized routes, cash pickup and offline apps remain pending.

## Customer returns / RMA

**Sales → Customer returns** (`/returns/`) now covers invoice-based requests, independent approval, pickup, one-time inspection, quarantine and independent finance credit. Good and damaged quantities return to separate stock states at original dispatch value; partial returns preserve exact currency. Open RMAs reserve quantity against duplicate returns/manual credits. Browser request keys and linked credit notes prevent repeated posting; cancellation cannot discard picked-up/inspected goods. All-unaccepted receipts close without stock or credit. See [Customer returns, controls and migration verification](docs/CUSTOMER_RETURNS.md).

Migrations `0036`–`0041` were applied locally after backup with existing business record counts preserved. Existing role groups require explicit new Customer returns grants; OTP defaults and customized roles were preserved.

## SRS implementation boundaries

This is a working foundation, not completion of the full multi-phase SRS. The following are still required before an operational ERP rollout:

| SRS area | Current status / remaining work |
| --- | --- |
| Organisation and access | Single company; editable role matrices, user/site assignments and authentication workflows implemented. Multiple legal entities/GST registration hierarchy, broader cross-module access acceptance and dedicated external-portal role policy remain. Sensitive-action step-up, delegation/routing and linked dealer self-service are implemented. Monthly accounting periods are implemented; email OTP is enabled by default. |
| CRM and dealer network | Owner/site-scoped leads, follow-ups, versioned KYC, independent credit/onboarding approvals, reviewed amendments, monthly targets and source performance implemented. Dated territory hierarchy, dealer ownership and beat planning implemented. Unified project pipeline implemented; master/contact deduplication, shared collaboration and dealer-originated order requests remain. Prospect consolidation and linked dealer read-only self-service are implemented. |
| Sales | Price list with slabs and dealer prices, GST orders, credit/overdue blocking, partial dispatch and short-close. Quotations, derived ATP/backorder validation, holds and order revisions implemented. Firm order-line reservations and linked dealer read-only self-service are implemented; lot/bin ATP, margin floors and dealer order requests remain. |
| Procurement | Purchase requests, reorder suggestions, RFQ with landed-cost comparison, award, PO approval by value. Inbound gate, weighment and GRN with accepted / rejected / damaged / quality-hold quantities and lab release. Supplier invoices with three-way match, duplicate check, exception queue and debit notes / returns. Supplier payments are implemented; budget checks remain. |
| Inventory | Stock states, weighted-average valuation, stock card, transfers with in-transit and discrepancy, damaged-stock disposition, blind cycle counts with recount and approval, ageing and slow-moving. Production lot traceability, bin masters, put-away and bin moves are implemented; bin-directed picking and full balances/reservations by lot remain. |
| Production and quality | Versioned recipes, process orders, material issue, variance and actual costing, shift log, packing reconciliation, IS-standard specifications, immutable results, calibration control, release / deviation / reject, COA and batch traceability. Complaint-linked CAPA is implemented. Production planning against demand, PLC/SCADA data and full stock recall automation remain. |
| Logistics | Gate, immutable weighments with tolerance approval, loading, invoice, gate-out, POD, freight rates and transporter bill check. Trip exceptions, return-to-origin and reviewed POD/freight corrections are implemented. Drivers record POD with photo and road exceptions from the app. Weighbridge hardware and advanced redelivery remain; GPS tracking is not planned (client decision). |
| Finance and GST | GST tax invoices, receipts with allocation, credit notes, dealer ledger and ageing. GL, AP payments, journal approvals, bank reconciliation, assets/depreciation, statements, historical close review and year-end retained-earnings carry-forward/reopening are implemented. Cost centres, versioned budgets and advisor-set TDS deductions/challans are implemented. E-invoice/e-way bill connectors, statutory filing, customer advance refunds, advanced bank matching, external bank evidence validation and finance UAT remain. |
| Schemes and claims | Versioned incentive rules, retained calculations, entitlements/accrual, approved dealer-credit/bank payouts, star programmes, complaints/CAPA and customer RMA implemented. Campaign exclusions, broader commissions, automated recoveries and external settlement integrations remain. |
| Android and integrations | One Android app (android/) for staff, sales, dealers and drivers over the token API v1 (docs/API.md), with the full web ERP inside the app. Driver logins (admin-linked) see their trips and record POD with photo and road exceptions; no GPS tracking (client decision). Push notifications, offline drafts, release signing and GST/bank/payment/WhatsApp/weighbridge integrations remain. |
| Production operations | AWS deployment ready ([docs/DEPLOY.md](docs/DEPLOY.md)): Terraform (EC2 + Docker, RDS PostgreSQL with backups, ECR, Secrets Manager, CloudWatch alarms) and GitHub Actions CI/CD (tests on SQLite and PostgreSQL, image to ECR, SSM deploy with health check and rollback, signed Android releases). The full test suite passes on PostgreSQL. Applying it needs the company's AWS account, domain and SMTP; load testing, a restore drill and UAT remain. |

No external banking, GST, weighbridge or payment calls occur in this implementation. Hardware and tax rules require the actual business configuration. A failed quality test remains recorded; no application action silently deletes it. Direct database operators remain outside the application audit boundary.

## Stabilization verification

The purchase → quality release → production → sales → collection cycle, weighbridge/POD traceability, supplier/sales returns, financial form retries, site boundaries and failure rollback have integrated regression coverage. High-volume valuation cases exercise actual currency values across production, packing and transfer shortages. [Baseline verification report](docs/BASELINE_VERIFICATION.md) records the evidence and remaining rollout gates. This is developer verification with fictional data; company finance/process UAT and PostgreSQL concurrency validation are still required.

## Verify

```powershell
python manage.py check
python manage.py test
```

For repeatable desktop/mobile visual checks, install the optional Playwright package and Chromium, then run `python scripts/browser_smoke.py`. It creates an isolated test database and local test server, uses fictional accounts and in-memory email, completes the two-step login, and captures authentication/access/ERP pages into ignored `test-results/`. No real email is sent and no production credentials are used.

The CRM milestone verification ran 276 tests (272 passed, four opt-in browser tests skipped), then all four browser tests passed separately. Reproduce the browser run with `RUN_BROWSER_TESTS=1 python manage.py test erp.test_crm_browser erp.test_business_browser erp.test_finance_browser accounts.test_browser`.

The subsequent scheme milestone ran 302 tests (297 passed, five opt-in browser tests skipped), with all five browser tests also passing explicitly. Include `erp.test_schemes_browser` in the browser command above for scheme coverage.

The territory/beat milestone ran 374 tests (367 passed, seven opt-in browser tests skipped), and all seven browser tests passed explicitly. See [Territory verification](docs/TERRITORIES_BEATS.md) for the complete reproducible command.

The project-pipeline milestone ran 399 tests (391 passed, eight browser checks skipped by default), with all eight browser checks passing explicitly. See [Project verification](docs/PROJECT_PIPELINE.md) for the complete command.

Tests exercise authentication, throttling, password recovery and token expiry/single-use, session invalidation, role/permission injection, Sales/Purchase isolation, disabled users, site isolation, maker-checker, stock rollback, credit limits, quality release and HTTP pages.

## Project layout

`config/` contains Django settings and routes. `erp/models.py` defines persisted data, `erp/services.py` contains transactional workflow rules, `erp/views.py` enforces permissions and site scope, `erp/forms.py` validates input, `templates/` holds HTML, and `static/` holds Bootstrap, custom CSS and JavaScript. `erp/migrations/` contains the database schema history.

SQLite is for local development and evaluation. Choose PostgreSQL and test concurrent stock/credit/OTP workflows before multi-user production use. Production requires `DJANGO_DEBUG=0`, a unique `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` (for example `https://erp.sistech.co.in`), HTTPS, a production WSGI/ASGI server and static file serving. With `DJANGO_DEBUG=0`: secure cookies, HTTPS redirect and HSTS (`DJANGO_HSTS_SECONDS`, default one year) are enabled, and OTP is required for every sign-in unless `EMAIL_OTP_SKIP_FOR_USERNAME=1` is set explicitly. Behind an HTTPS reverse proxy set `DJANGO_BEHIND_HTTPS_PROXY=1`. SMTP credentials belong in the deployment environment or an ignored local `.env`.

Reference documentation used for the implementation: [Django transactions](https://docs.djangoproject.com/en/5.2/topics/db/transactions/) and [Django authentication](https://docs.djangoproject.com/en/5.2/topics/auth/default/).


## People, dealer self-service and sales pipeline

The People section groups **C&F**, **Sales Promoter / Handling Agent / Transporter**, **Dealer**,
**Retailer** and **Mason**, in that order. Existing distributors, institutional customers and suppliers
remain available. Dealer/retailer creation continues through reviewed CRM onboarding; agents/C&F use
partner masters and masons reuse the influencer register.

**Channel network (upline / downline).** Every partner can have one upline on a higher level:
C&F → sales promoter / handling agent / transporter → dealer or distributor → retailer or project buyer;
masons link to a dealer or retailer. The upline is optional (a dealer may deal with the company directly),
is changed only from the partner page (*Channel network → Move under*, `change_partner` permission,
optional reason, audited as *Upline changed*), cannot point to a lower level or loop, and is cleared if a
type change makes it invalid. A partner with people under it cannot be deleted. `/people/` shows each
level's count with a link to the records still missing an upline, and a searchable network tree
(C&F → promoter/agent → dealer, with retailer and mason counts). The partner page shows the upline
chain, the downline by type, and this month's net sales of the partner vs. its whole network.
`/partners/?upline=<id>` and `?upline=none` filter the list. Rules: `erp/network.py`.

Super administrators can link a login from **Users → User details → Manage dealer access** (or Django
administration). The normal user-screen flow requires a reason and recent identity confirmation,
checks active dealer/non-staff login/email eligibility and signs out previous sessions on change.
A linked active user sees `/dealer/`, their own confirmed orders/open invoices/recent receipts,
`/dealer/invoices/`, and `/my-ledger/` with filtered CSV/PDF downloads. Account selection always comes
from the persisted link; the link does not grant internal ERP module permissions. Existing password +
email OTP rules still apply. Inactive links/dealers cannot use self-service. Provisioning is admin-managed;
no automatic invitation or real email is sent by access linking.

Dealer CRM and project pipelines support list/board views with preserved filters and bounded stage cards.
Projects add owner/site/expected-close filters, overdue/slipped/inactive health flags, stage-review age,
a source-evidence checklist and a monthly weighted planning forecast. **Create project opportunity** on
a CRM lead pre-fills only an accessible source. Stage transitions keep their existing evidence gates.
Forecasts are estimates, not recognized revenue; a board visit never changes a stage or posts a transaction.

See the [whole-system review and advanced pending register](docs/SYSTEM_REVIEW_2026_11_25.md) for current
module boundaries, priority order and verification evidence. Channel hierarchy/agent contracts and
commission payouts, dealer-originated order requests, API/mobile, external integrations and production
acceptance remain open.
