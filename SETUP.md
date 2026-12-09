# Setup

1. Create a public repository named **manavmann** under your GitHub account **manavmann**. If it already exists, use that repository.
2. Extract the ZIP. Upload the contents (README.md, assets/, scripts/, .gitignore) into the root of the repo. Commit to the default branch. SETUP.md is optional.
3. Open https://github.com/manavmann to view the profile. The SVGs are already generated; no Actions workflow or external service is required.

## Terminal alternative (macOS)

For a new or existing repository, clone it first, then copy the extracted contents into the cloned directory (not into a nested folder). Review `git status` before committing.

```bash
git clone https://github.com/manavmann/manavmann.git
cd manavmann
# Replace the path below with the actual extracted folder path.
cp -R ~/Downloads/manavmann-profile/. .
git add README.md assets scripts .gitignore
git commit -m "Customize animated GitHub profile"
git push
```

## Edit the profile later

Edit `scripts/build_svgs.py` (NAME, TAGLINES, WHOAMI, PROJECTS, EXPERIENCE, STACK), update the alt text and links in README.md to match, and run:

```bash
python3 scripts/build_svgs.py
git add README.md assets scripts
git commit -m "Refresh profile"
git push
```

The generator uses only Python's standard library. Both themes are regenerated together. The animated cluster is a conceptual illustration, not a live telemetry visualization.

Review all education, skills, employment history and contact details before publishing. Employment is based on your supplied resume, not independently verified; the project descriptions avoid previously unverified adoption and performance metrics. The layout and generator are adapted from Derek Sun's supplied archive with his permission as stated by you. The original contribution-snake workflow was not used, so no scheduled writes or additional GitHub permissions are needed.
