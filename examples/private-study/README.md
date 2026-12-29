# Build a private study page

Pick a reading, add a question you want to answer, and put the page on a subdomain you control. You can keep your main site on GitHub Pages. This optional exercise uses a separate Cloudflare Worker to serve HTML and Cloudflare Access to decide who can read it.

You need a domain active in the same Cloudflare account as your Worker, permission to manage Access, and an unused hostname such as `study.example.com`. Replace that example throughout. Leave the root domain and its existing DNS records alone.

## 1. Start with a public-safe sample

From the repository root, copy the [sample Worker](worker.mjs) into the ignored folder.

```sh
mkdir -p for-me
cp -i examples/private-study/worker.mjs for-me/study-example.mjs
git check-ignore -v for-me/study-example.mjs
```

If you already have a Worker there, decline the overwrite and choose a new filename. Confirm Git reports the ignore rule. It cannot hide previously committed files. Keep personal edits out of the example, the public site and pull requests.

## 2. Put a sign-in screen in front of the hostname

1. In Cloudflare Zero Trust, open **Access controls → Policies**. Create an **Allow** policy named **Only Me**. Use one **Include → Emails** rule with your exact sign-in email. A domain-wide rule would also admit other people.
2. In **Applications**, create a [self-hosted application](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/). Add the public hostname `study.example.com`. Leave the path blank to cover the whole host.
3. Attach only **Only Me**, choose a login method you can use, and save. Check for any more specific Access applications or bypass rules that could leave a path open.

## 3. Connect a harmless placeholder

1. In **Workers & Pages**, create a separate **Hello World** Worker. Deploy the placeholder without personal material.
2. Open the Worker's **Domains** or **Settings → Domains & Routes**. [Add a custom domain](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/). If the picker searches zones, select `example.com` first, then enter **study** in the subdomain field. Confirm the full hostname before saving.
3. Disable this Worker's production `workers.dev` URL and preview URLs. Check that no other routes point to it.
4. Visit the custom domain in a fresh private window. Expect a login challenge before Hello World appears. Sign in and confirm you can see the placeholder.

## 4. Deploy the example and test both paths

In **Settings → Variables and Secrets**, add an [encrypted secret](https://developers.cloudflare.com/workers/configuration/secrets/) named `OWNER_EMAIL` with the same address used in the policy. Save it for production.

In your local copy, replace `study.example.com` with your hostname. In **Edit code**, replace the placeholder with the complete file and deploy. Keep the sample reading for now.

Run these checks without browser cookies, substituting your hostname.

```sh
curl -I https://study.example.com/
curl -I https://study.example.com/papers/
```

A typical signed-out response is a redirect to Cloudflare Access. A 200 showing the reading is a stop signal. A 403 or 404 alone does not prove the policy works. Check the following before adding personal content.

- In a signed-out browser, both paths require login. The default Worker URL cannot serve the page.
- After signing in as the owner, both paths show the reading. If you see Forbidden, check the hostname and the secret against the email your login provider returns.
- Use the Access policy tester with a different identity if available. Confirm it is denied.

**What protects the page?** Access enforces the policy. The Worker also checks the hostname and email, but a client can supply headers to an unprotected endpoint. Never rely on the email header alone. For independent verification, follow Cloudflare's [signed token validation guide](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/).

## 5. Make it yours

Copy the HTML section in your local file for each reading. Add a link and a question you can answer after reading. Redeploy through the same editor and repeat the signed-out checks. Anyone with permission to read the Worker source may see your list, including earlier deployments. Keep credentials and sensitive notes out of the HTML.
