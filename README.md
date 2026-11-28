# Azubi website

The website for Azubi, hands-on classes for kids and adults in the San Francisco Bay Area.
It is a plain static site (HTML, CSS and a little JavaScript) with no build step.

## Pages

| File | Page |
|---|---|
| `index.html` | Home |
| `vans/index.html` | Azubi Vans, camper van build classes |
| `kids/index.html` | Azubi Kids, classes for grades 2 to 10 |
| `style.css` | All styles. Colors and fonts are variables at the top. |
| `script.js` | Interest form handling |
| `404.html` | Page-not-found page |

## Preview on your computer

Open `index.html` in a browser, or run `python3 -m http.server` in this folder and
visit http://localhost:8000.

## Publish with GitHub Pages

1. In the repository on GitHub, open **Settings**, then **Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**, pick `main` and `/ (root)`, and save.
3. The site appears at `https://<username>.github.io/<repository>/` within a minute or two.

## Use your own domain

1. In **Settings**, then **Pages**, enter the domain (for example `azubiworkshop.com`) under **Custom domain**. GitHub adds a `CNAME` file to the repository.
2. At your domain registrar, add the DNS records GitHub lists in its custom domain instructions.
3. Once the check passes, turn on **Enforce HTTPS**.

## Connecting the forms

GitHub Pages cannot receive form submissions, so the two interest forms do not send
anything yet. To collect sign-ups, connect them to a form service such as Formspree
or a Google Form, then update `script.js`.
