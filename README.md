<div align="center">

<img src="./ibtools_website/public/images/ibtools-mark.svg" alt="IBTools" width="96" height="96" />

# IBTools Website

**The main website of the IBTools organization: its vision, and the suite of free, open-source tools for ministry.**

A [Frappe Framework](https://frappe.io/framework) app (`ibtools_website`) for Frappe 16 and 17 · MIT-0

</div>

## What it is

IBTools builds open-source software for Christian ministry. This app is the organization's own website: the
home page that lays out the vision, an About page, a page for every tool in the suite, a Get Involved page and a
Support page, all in the look that the Churchit member app and website share.

| Tool | For | Page |
| --- | --- | --- |
| Churchit | Church management | `/tools/churchit` |
| Evangelizeit | Personal evangelism | `/tools/evangelizeit` |
| Campit | Camp management | `/tools/campit` |
| Missionsit | Missionary tools | `/tools/missionsit` |
| Agencyit | Missionary agencies | `/tools/agencyit` |
| Schoolit | School management | `/tools/schoolit` |
| Bibleit | Bible study tools | `/tools/bibleit` |

## Pages

| Address | Page |
| --- | --- |
| `/` | Home: the vision, a turntable of every tool, the suite, how it is built, how to help |
| `/about` | About IBTools: mission, story, vision, statement of faith (once filled in) |
| `/tools` | Every tool, with its documentation, demo, support and source links |
| `/tools/<slug>` | One tool: what it is, docs, demo (with its sign-in), support, code, what it does |
| `/get-involved` | Pray, write code, test, translate, write documentation, tell us what you need |
| `/support` | Where to get help with each tool, and how to reach IBTools |
| `/contact` | Frappe's own contact form; messages arrive in the desk |

The navbar is Home, About, Tools (a menu of every published tool), Get Involved and Support, with a light/dark
switch.

## Editing the site

Everything on the pages is data you edit in the desk, so no one needs to touch code to change the words:

- **IBTools App** (`/desk/ibtools-app`): one record per tool. Its name, category, status (Available, Preview,
  In Development, Planned), color, icon and logo, tagline, summary, description, who it's for, highlights, and the
  links visitors need: documentation, demo (with a demo-only username and password, shown publicly), install,
  source code, issue tracker, chat and email. A tool's page lives at `/tools/<slug>`; the slug is set once and
  never changes, so links to the page never break. Untick **Published** to take a tool off the site.
- **Screenshots** on an IBTools App come from the tool's own documentation, so nobody takes them twice. Set
  **Screenshots Address** to the folder that holds them, and add a row for each screen. The files are named as
  Churchit's `docs/screenshots.py` names them: `<image name>-<desktop|mobile>-<light|dark>.webp`. Pages load them
  from that folder, so a retaken screenshot shows up by itself, and one that is gone leaves the page.
- **Ways to Get Started** on an IBTools App are the ways to install it (Churchit has three: Frappe Cloud, Docker and
  an existing Frappe bench), each with who it suits, its cost, its effort and a link. They show side by side on
  the tool's page, and its "Get started" button leads to them. Without any, the button opens the tool's own
  Get Started address.
- **IBTools Website Settings**: the home page's title and introduction, the verse under it, the vision and its
  principles, the mission statement, About Us, the statement of faith, and the contact links.
- **Website Settings**: the navbar and footer links, as on any Frappe site. A navbar link to `/tools` with no
  links under it gets the menu of tools by itself, so a new tool shows up without editing the menu.
- **Contact Us Settings**: the contact form's heading, introduction and subjects, and where to forward messages.

### Starter content

Installing the app adds the seven tools, the home page and About copy, the navbar, the footer and the contact
form. After that the content belongs to the site's editors: a migrate never puts back a tool someone deleted
or a sentence someone rewrote. To add any missing piece again (empty fields are filled, deleted tools come
back, edited ones are left alone):

```bash
bench --site <site> execute ibtools_website.install.add_starter_content
```

## Look and feel

The site uses Frappe's own website pages and design tokens, set in the "Order of Service" look of the Churchit
member app: paper and ink, Newsreader serif titles over a thick-thin rule, hairlines between entries instead of
boxes, quiet buttons, and one accent color for "now" and "do this". Each tool's page takes that tool's color as
its accent.

| File | What it holds |
| --- | --- |
| `public/css/palette.css` | The theme: Frappe's Espresso tokens retuned to paper and ink, light and dark, and the accent |
| `public/css/order_of_service.css` | The type, rules and motion shared with Churchit (keep in step with Churchit's copy) |
| `public/css/site.css` | IBTools' own layout and components (`ibt-*`) |
| `public/css/fonts.css` | Newsreader (SIL OFL) and Frappe's Inter |
| `public/js/site.js` | The current page in the navbar, and the home page turntable |
| `public/js/theme_mode.js` | The light/dark switch, applied before first paint |

**Themes.** A new theme is a copy of `palette.css` with other values: keep the same token names, and keep
`--accent` the one color for "now" and "do this".

**The turntable.** Every tool's icon and name stand on a slowly turning ring; the tool in front is named
underneath with its category, status and tagline. It stops while the pointer is over it, while a tool has the
keyboard focus and while it is off screen, and stays where a visitor leaves it once they turn it by hand
(previous/next, arrow keys or a drag) or press pause. Visitors who ask for reduced motion get a still ring they
turn themselves, and without JavaScript the tools are a plain row of icons.

## Installing

Frappe 16, or Frappe 17 (the `develop` branch), with Python 3.14 and Node 24. The app is built and tested on
Frappe 16. It also installs on Frappe 17 but has not been tested there yet: report anything that looks wrong.

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app https://github.com/IBToolsDev/ibtools_website --branch main
bench --site <site> install-app ibtools_website
```

Give the website a site of its own: it takes over the site's home page (`/`), About page, navbar and footer.
Visitors land on the home page; a signed-in desk user still lands in the desk.

## Contributing

Run the tests before you push:

```bash
bench --site <site> set-config allow_tests true
bench --site <site> run-tests --app ibtools_website
```

This app uses `pre-commit` for formatting and linting:

```bash
cd apps/ibtools_website
pre-commit install
```

CI runs the tests on every push to `main` and the linters on every pull request.

## License

[MIT No Attribution (MIT-0)](LICENSE). Use it, change it, host it and share it, with no attribution required.

Newsreader is under the SIL Open Font License (`public/css/fonts/newsreader/OFL.txt`).
