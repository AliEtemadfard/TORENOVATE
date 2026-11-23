# Project Demonstration Guide

Six ordinary CMS project records were added to the local website for the client
demonstration. Every title starts with **DEMO**. The copy and photographs are
explicitly illustrative; these are not completed TORENOVATE projects.

Open [Projects in the local admin](http://localhost:8000/admin/project/list).
The records can be edited normally, including their text, Service, visibility,
Featured flag, gallery layout, and photographs.

## The examples

| Project | Primary Service | Visibility | Featured | Gallery |
| --- | --- | --- | --- | --- |
| DEMO - Whole-Home Renovation | General Contracting | Published | Yes | Before / During / After; 3 images |
| DEMO - Basement Renovation | Basement Renovation | Published | Yes | Before / After; 2 images |
| DEMO - Kitchen Renovation | Kitchen Renovation | Published | Yes | Final only; 1 image |
| DEMO - Bathroom Renovation | Bathroom Renovation | Published | No | Before / After; 2 images |
| DEMO - Deck and Exterior Renovation | Decks & Exterior Renovation | Published | No | Final only; 1 image |
| DEMO - Kitchen Draft (Admin Only) | Kitchen Renovation | Draft | Yes | Before / During / After; 3 images |

Existing projects, service records, Home content, and reviews were preserved.
The five published samples appear in the portfolio; the three published Featured
samples are homepage candidates. The Draft sample is private even though its
Featured checkbox is enabled.

## Suggested client walkthrough

1. **Define a project.** Open Whole-Home Renovation. Explain its title, URL slug,
   summary, detailed description, objectives, scope, and optional details. The
   summary appears on cards; the longer content belongs to the project page.
2. **Classify it by Service.** Each project has one primary Service. This controls
   its service label and portfolio filter. There is no independent Category
   field. Open [the portfolio](http://localhost:3000/projects) and select each
   service, or use a link such as
   [Kitchen projects](http://localhost:3000/projects?service=kitchen-renovation).
3. **Explain photographs.** Use **Manage photos** on a project. Show image stages,
   numeric order, captions, alternative text, the illustrative checkbox, and the
   cover selection. These samples reuse illustrative photographs across stages
   intentionally; their captions make this clear. Each uploaded image has its
   own stored file so editing one does not remove the others.
4. **Compare gallery layouts.** Open the Whole-Home, Basement, and Kitchen public
   pages to compare the three layouts. Click a photograph to demonstrate the
   existing gallery viewer.
5. **Explain homepage selection.** Open [Home](http://localhost:3000/). It shows
   up to three published Featured projects, newest first. Bathroom and Deck are
   published but not Featured, so they remain in the portfolio without appearing
   in the homepage selection.
6. **Explain drafts.** Open Kitchen Draft and use **Secure preview**. It is visible
   to the signed-in owner but absent from the public portfolio, homepage, and
   public project URL. Publishing it would make it eligible for the portfolio
   and, because it is Featured, the three-project homepage selection. No public
   visibility is granted by Featured alone.
7. **Demonstrate an edit.** Change a sample summary or cover, save, and refresh
   the relevant public page. Clear Featured to remove only its homepage candidacy;
   use Hidden/Archived to remove it from the public portfolio as well.

These are database records, not automatic frontend fixtures. They do not return
automatically if removed. After the demonstration, keep, edit, hide/archive, or
delete the DEMO records using the existing administration controls.

## Public examples

- [Whole-Home Renovation](http://localhost:3000/projects/demo-general-contracting)
- [Basement Renovation](http://localhost:3000/projects/demo-basement-renovation)
- [Kitchen Renovation](http://localhost:3000/projects/demo-kitchen-renovation)
- [Bathroom Renovation](http://localhost:3000/projects/demo-bathroom-renovation)
- [Deck and Exterior Renovation](http://localhost:3000/projects/demo-exterior-decks)

The Draft sample intentionally has no public link in this guide. Use the admin
row actions to preview it while signed in. All addresses above are local.
