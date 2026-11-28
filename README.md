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
| `script.js` | Sends the interest forms to the form API |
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

## The form API

GitHub Pages only serves files, so it cannot receive the two interest forms. They
are sent to a small server in this repository instead:

| Path | What it is |
|---|---|
| `api/` | A Go server with one job: accept `POST /interest` and save it to a SQLite file. |
| `api/Dockerfile` | Builds the server into a container image. |
| `helm/azubi/` | Helm chart that runs the image on the Kubernetes cluster at `https://azubi.scotsgym.duckdns.org`. |
| `.github/workflows/api-image.yml` | Tests the server and, on `main`, publishes the image to `ghcr.io/awesomescot/azubi-api`. |

`script.js` posts each form to the API. The API only accepts forms from the websites
listed under `allowedOrigins` in `helm/azubi/values.yaml`, limits each visitor to 5
sign-ups per 10 minutes, and does not store visitors' IP addresses.

### Run it on your computer

In one terminal, start the API (needs Go):

```bash
cd api && DB_PATH=./azubi.db ALLOWED_ORIGINS=http://localhost:8000 go run .
```

In another, serve the site and open http://localhost:8000:

```bash
python3 -m http.server 8000
```

On `localhost` the forms post to the local API automatically. `cd api && go test ./...`
runs the tests.

### Deploy to the cluster

Pushing a change under `api/` to `main` publishes a new image. Deploying it is a
manual step, run on the cluster's server from a checkout of this repository:

```bash
helm upgrade --install azubi helm/azubi --namespace azubi --create-namespace --wait
```

The image tag is `latest` by default, so to pick up a newer image without any chart
change, restart the pod:

```bash
kubectl -n azubi rollout restart deployment/azubi-api
```

To pin an exact build instead, add `--set imageTag=sha-<full commit sha>` to the Helm
command.

**First deploy only.** A new GHCR package may start out private, and the cluster then
cannot pull it. The simplest fix is to make the package public (GitHub profile, then
**Packages**, `azubi-api`, **Package settings**, **Change visibility**); the code is
public already. Otherwise, create a registry pull secret in the `azubi` namespace and
add `--set 'imagePullSecrets[0].name=<secret name>'` to the Helm command.

Check that it is up:

```bash
curl https://azubi.scotsgym.duckdns.org/health
```

### Read the sign-ups

```bash
kubectl -n azubi exec deployment/azubi-api -- /azubi-api export > ~/azubi-signups.csv
```

The file has one row per sign-up. The `answers` column holds the form's other
questions as JSON.

### Things to know

- **This repository is public.** Never commit an export, a database file, a
  password or a token. `.gitignore` blocks `*.csv` and `*.db`, but run the export
  outside this folder anyway.

- The sign-ups live on a 1 GB volume in the cluster (`azubi-data`). The chart
  keeps that volume if the release is uninstalled, but nothing backs it up; run the
  export now and then.
- The server runs as a single copy, because SQLite is one file. Do not raise
  `replicas`.
- When the site moves to its own domain, add that origin (for example
  `https://azubiworkshop.com`) to `allowedOrigins` in `helm/azubi/values.yaml` and
  deploy again, or the forms will be refused.
- `.nojekyll` tells GitHub Pages to publish the files as they are. Without it, Pages
  would try to process the Helm templates.
