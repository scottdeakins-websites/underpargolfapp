# Under Par Performance Golf — website

Static site for underpargolfapp.com, deployed by Netlify from `main` (publishes `public/`).

## Editing
- Pages: `src/content/pages/*.md` · Blog posts: `src/content/posts/*.md`
- Styles: `src/assets/style.css`
- Rebuild after any change: `pip install markdown pyyaml && python3 src/build.py`, then commit `public/` too.

## Sign-up flow (Dec 2026: App Plan $49/mo, $490/yr)
- Stripe links, prices and Zapier hooks are constants at the top of `src/build.py`.
- Buy buttons (`data-buy`) go straight to Stripe with a `client_reference_id`; after paying, Stripe returns to
  `/pages/welcome?plan=…&session_id=…`, where the player survey is shown with `session_id` as a hidden field.
- The survey can also be done first (join pages and the bottom of each landing page), then Stripe.
- `src/assets/forms.js` waits for the Zapier send (2.5 s fallback). The spam trap field is `hp_field_x`.
- Google Ads landing pages (noindex): `/pages/golf-practice-plan`, `/pages/golf-training-program`, `/pages/golf-coaching-app`.

## SEO
- Old Shopify URLs are kept (`/pages/...`, `/blogs/<topic>/<post>`), so rankings carry over when the domain moves.
- `public/_redirects`: posts not migrated yet send visitors to their topic page (302).
- Each page has its own title/description, canonical URL, JSON-LD (Organization, Service at $39, BlogPosting, FAQ, breadcrumbs), plus sitemap.xml and robots.txt.

## To do
- Swap in the Mighty Forms sign-up URL (`SIGNUP_URL`)
- Migrate the remaining 56 blog posts
- Move privacy policy and terms off Shopify before the domain switches
- Point underpargolfapp.com at Netlify, then resubmit sitemap in Search Console
