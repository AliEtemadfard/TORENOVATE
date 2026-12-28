# Updating Your Homepage

Open your existing TORENOVATE Content Manager, sign in, and choose **Homepage**
in the menu. This is the one place to edit the sections described below. You do
not need to enter a page key, write code, or edit JSON.

## Save and publish

- **Save changes** keeps the current publication status. If the page is already
  published, your saved changes become public immediately.
- **Save and publish** saves the form and makes the managed content public.
- **Save and unpublish** saves privately and removes managed Home content from
  public view. The website still opens with ordinary default copy and the default
  image; managed reviews and platform links are not shown.

After saving, refresh the public homepage. No application rebuild is needed.
There is no separate staged draft of an already published page. To prepare content
privately, unpublish first. If another window changes the page, reload the editor
before saving again so neither person's changes are overwritten.

## Hero Section

1. Edit **Hero Heading** and **Hero Description**. A blank heading uses the neutral
   default; a blank description stays hidden.
2. Choose an image using **Upload or replace Hero Background Image**. A preview
   appears before saving. The current saved custom image is also shown.
3. Write **Hero Image Alt Text** describing the photograph.
4. Leave the illustrative-image checkbox checked for examples or unapproved
   photography. Uncheck it only for approved real company photography. The
   setting records provenance for administration. No image sample notice is
   displayed publicly, for either the default or an uploaded photograph.
5. Save. To change the photograph later, choose another file. To return to the
   original image, select **Restore default image** and save without choosing a
   replacement file.

Use JPEG, PNG, or WebP, up to 12 MB and 40 megapixels. The system checks and
optimizes the file automatically. If validation fails, correct the listed errors
and select the file again. Replaced files are retained in private storage to
avoid deleting images referenced elsewhere; they are no longer publicly served
as the homepage image.

## Company Introduction

Edit **Introduction Label**, **Introduction Heading**, **Introduction
Description**, **Introduction Link Text**, and **Introduction Link URL**.

Use a path such as `/about` for another page on your site, or a complete
`https://...` address for an external page. External destinations open in a new
tab. Leave the link destination or link text empty to hide the link. This is
plain text; no formatting or HTML is needed. Longer descriptions wrap within the
existing two-column design and stack on mobile.

## Customer Reviews

- Select **Add review** and enter the reviewer name, review text, and source.
  Rating, date, and original-review URL are optional.
- A rating can be 1–5 stars. Leave **No rating** selected to omit stars.
- Enter the actual review date, for example `2026-11-15`. Existing dates written
  in another readable format are retained.
- Check **Approved for public display** only after verifying the review and
  permission to publish it. New reviews start unchecked.
- Edit a review directly in its card. Use **Move up** or **Move down** to change
  the public order.
- Uncheck approval to keep a review privately without showing it on the website.
- Select **Delete review**, confirm, and save to remove it. Before saving, reloading
  the editor discards unsaved changes, including a pending deletion.

Only approved reviews from a published Home record appear publicly. Deleting,
disabling, or removing every review does not restore old quotations. With no
approved reviews, visitors see a short empty-state message. Reviews are managed
manually; this feature does not import or synchronize Google/HomeStars reviews.

These same reviews, their order and approval, review-platform links, and existing
recognition/award data also appear in **About → Reviews & recognition**. Use
**Homepage** as the single editing location and refresh either page after saving.
About does not have a separate review list. Removing or disabling a Home review
removes it from both pages. Existing award data is shared but still has no new
visual award editor.

## Review Platform Links

Enter the full official **Google Reviews Profile URL** and **HomeStars Profile
URL**. Leave either empty to hide its button. Empty fields never restore old
hardcoded destinations. The original-review URL in a review is a separate link.

## What still needs a developer?

Colors, fonts, logos, menu labels, section layout/order, and fixed template labels
still need a developer. Home SEO and additional body text are editable here.
Awards have an advanced validated JSON editor; all approved awards are shared
with About. Use About Page Management for shared company values/background and
warranty, and Page Contents (process) for the stages also displayed on Home.
Use Page Contents (contact) for contact information shared with every footer.
Services and projects use their existing editors; unpublished services and their
projects disappear from public pages rather than restoring defaults.

The generic Page Content screen is for other pages. Home is intentionally managed
through **Homepage** so there are no competing raw-data forms for the same page.
The public frontend must be connected to the same CMS for changes to appear.

See the [full homepage reference](README.md) for the remaining sections and limits.
Use **About Page Management** for About's page-specific text; see the
[About owner guide](ABOUT_PAGE_GUIDE.md). Shared reviews remain managed here in
Homepage.
