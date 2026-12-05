# Dashboard requirement — Native desktop app experience

The owner has tested the production dashboard in both the ChatGPT desktop app and an external browser.

Inside the desktop app, clicking document links produces:

"This content is blocked. Contact the site owner to fix the issue."

In the external browser, the tested link resolves to the correct local Markdown file, but displays raw, unformatted Markdown.

The owner does not want to use Terminal, launch an external browser or navigate raw Markdown files during normal book production.

## 1. Primary user experience

The production dashboard must be usable from within the ChatGPT Work desktop app wherever its preview capabilities permit.

Investigate the actual desktop preview restrictions before implementing changes.

Do not attempt to bypass application security restrictions.

## 2. Self-contained dashboard

Reduce dependence on external local file navigation.

Generate the dashboard with directly accessible, properly formatted content for:

- Production briefs.
- Current editorial text.
- Illustration prompts.
- Startup and resume prompts.
- Character references.
- Creative feedback.
- Production requirements.
- Historical decisions.
- Revision history.
- Approval status.
- Outstanding corrections.

Render Markdown into formatted HTML during dashboard generation.

Preserve headings, tables, lists and readable typography.

Use expandable panels or internal navigation rather than external Markdown links.

## 3. Visual artwork experience

Display the latest artwork prominently for each production unit.

Provide:

- Click-to-enlarge artwork previews within the dashboard.
- Historical artwork galleries.
- Revision identifiers.
- Latest versus approved artwork distinctions.
- Native image dimensions.
- Clean and technical page previews.

Investigate embedding lightweight image derivatives directly into the generated HTML if relative image references are blocked by the desktop preview.

Do not embed full-resolution original artwork unnecessarily.

Preserve original assets separately.

## 4. PDF review experience

Where direct PDF navigation is blocked, generate lightweight page images from the exact PDF candidate and display those images within the dashboard.

Provide access to the original PDF through a supported mechanism wherever possible.

Clearly distinguish visual previews from the actual publication PDF.

## 5. Prompt copying

Provide copyable startup prompts, resume prompts and consolidated illustration prompts.

Test clipboard behavior inside the desktop preview where possible.

Provide selectable text as a fallback if clipboard APIs are restricted.

## 6. Architecture

Maintain the repository as the authoritative source.

Generate the formatted dashboard automatically from the existing production records.

Do not manually maintain duplicate editorial text or prompts.

Keep the dashboard portable, lightweight and usable without additional software wherever possible.

Do not introduce a local server unless absolutely necessary and explicitly authorized.

## 7. Desktop verification

Verify the actual experience inside ChatGPT Work wherever technically possible.

Do not confuse successful filesystem checks with successful desktop application interaction.

If desktop preview restrictions prevent particular functionality, identify the exact limitation and propose the closest supported alternative.

Do not claim desktop functionality has been verified unless actually tested.

## 8. Acceptance criteria

During ordinary book production, the owner should be able to:

- Open the dashboard inside the desktop app.
- Browse all 23 production units.
- Inspect current and historical artwork.
- Read formatted production briefs.
- Read current editorial text.
- Inspect illustration prompts.
- Copy startup and resume prompts.
- Review creative feedback and revision history.
- Inspect clean and technical page previews.
- See updated production status.

The owner should not need Terminal or an external browser for these routine operations.

Integrate these requirements into the existing end-to-end usability preparation assignment.

Do not generate artwork, install software, stage, commit or push changes.

---

Before finalizing the self-contained HTML implementation, investigate whether the ChatGPT desktop app's built-in browser, accessible through Command+Shift+B, provides a better supported way to display our local production dashboard.

Distinguish between the embedded artifact preview and the built-in browser.

Investigate local file navigation, image loading, PDF viewing, clipboard functionality and dashboard refresh behavior.

Our objective is a fully functional publishing studio inside the desktop app, without requiring the user to open Terminal or an external browser.

Do not bypass security restrictions, install software or introduce new services without authorization.

Choose the simplest reliable architecture supported by the actual desktop environment.

---

i have chat just with the dashboard.. I want to click that file and see the rendered html

---

Stop attempting to make the HTML attachment viewer render production-dashboard.html. The latest owner screenshots confirm that it consistently opens the source code.

Do not replace our primary interactive dashboard with a static PDF.

Investigate the following supported alternatives:

1. Rendered HTML code-block Preview inside ChatGPT.
2. A local website accessed through the ChatGPT desktop app's built-in browser, using localhost rather than file:// navigation.
3. ChatGPT Sites and its suitability for our publishing studio.

Consult current official OpenAI documentation.

Prioritize the local website approach if it can provide reliable access to current repository data while remaining inside the desktop app.

Our requirements remain:

- No Terminal commands for ordinary users.
- No manual server startup.
- No external browser required for routine operation.
- Interactive artwork galleries.
- Formatted editorial content.
- Copyable prompts.
- Access to revision history.
- Automatic reflection of production changes.
- Portability between computers.
- Fully conversational management.
- No public exposure of private artwork or repository contents.
- Preservation of existing security restrictions.

Investigate whether the existing dashboard can be reused rather than rebuilt.

If a local service is proposed, assess automatic startup, shutdown, localhost-only binding, workspace boundaries, security, dependencies and portability before implementation.

First perform a minimal feasibility test using non-sensitive sample data. Do not publish private book content or connect external services without authorization.

Report which approaches actually work in our desktop environment, rather than relying solely on documentation.

Preserve the investigation and its conclusions in the studio management documentation.

Do not undertake another major implementation until feasibility has been established.

---

One important clarification for the dashboard investigation:

We do not need native PDF rendering or arbitrary local file navigation inside the desktop app.

The repository already contains original PNG/JPG artwork, PDF documents and tools for generating PDF-derived image previews. The latest self-contained dashboard reportedly contains 196 embedded images.

The dashboard can display lightweight PNG/JPEG previews of the exact PDF candidates while preserving the original PDFs separately.

Therefore, our primary requirement is simply a reliable HTML renderer supporting CSS, embedded images, basic JavaScript, expandable sections and prompt copying.

Do not overengineer the solution with a PDF rendering engine, database, complex web application or unnecessary infrastructure.

First establish the simplest supported way to render our existing self-contained HTML dashboard inside the desktop app, including a reliable way to reopen or refresh the latest generated version.
