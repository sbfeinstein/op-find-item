# Contributing

Contributions are welcome, and they are greatly appreciated! Every little bit helps, and credit will always be given.

You can contribute in many ways:

## Types of Contributions

### Report Bugs

Report bugs at https://github.com/sbfeinstein/op-find-item/issues.

If you are reporting a bug, please include:

- Your operating system name and version.
- Any details about your local setup that might be helpful in troubleshooting.
- Detailed steps to reproduce the bug.

### Fix Bugs

Look through the GitHub issues for bugs. Anything tagged with "bug" and "help wanted" is open to whoever wants to
implement it.

### Implement Features

Look through the GitHub issues for features. Anything tagged with "enhancement" and "help wanted" is open to whoever
wants to implement it.

### Write Documentation

op-find-item could always use more documentation, whether as part of the official docs, in docstrings, or even on
the web in blog posts, articles, and such.

To preview the docs locally:

```sh
just docs-serve
```

This starts a local server at http://localhost:8000 with live reload. Edit files in `docs/` or add docstrings to your
code (the API reference page is auto-generated).

You can also build the docs:

```sh
just docs-publish
```

### Submit Feedback

The best way to send feedback is to file an issue at https://github.com/sbfeinstein/op-find-item/issues.

If you are proposing a feature:

- Explain in detail how it would work.
- Keep the scope as narrow as possible, to make it easier to implement.
- Remember that this is a volunteer-driven project, and that contributions are welcome :)

## Get Started!

Ready to contribute? Here's how to set up `op-find-item` for local development.

1. Fork the `op-find-item` repo on GitHub.
2. Clone your fork locally:

   ```sh
   git clone git@github.com:your_name_here/op-find-item.git
   ```

3. Install your local copy with uv:

   ```sh
   cd op-find-item/
   uv sync
   ```

4. Create a branch for local development:

   ```sh
   git checkout -b name-of-your-bugfix-or-feature
   ```

   Now you can make your changes locally.

   You can install in editable mode with live updates based on source changes:

   ```sh
   uv tool install --editable .
   ```

5. When you're done making changes, check that your changes pass linting and the tests:

   ```sh
   just qa
   ```

   Or run the tests alone:

   ```sh
   just test
   ```

6. Commit your changes and push your branch to GitHub:

   ```sh
   git add .
   git commit -m "Your detailed description of your changes."
   git push origin name-of-your-bugfix-or-feature
   ```

7. Submit a pull request through the GitHub website.

## Python and dependencies

The package supports Python 3.11 and newer. CI tests the supported floor and
newer supported versions (currently 3.11 through 3.14). Keep runtime dependency
requirements at their lowest compatible versions rather than pinning exact
versions; `uv.lock` records the reproducible development and CI environment.
When changing dependency requirements, update the lockfile with `uv lock` and
run the test suite on the supported Python versions.

## Pull Request Guidelines

Before you submit a pull request, check that it meets these guidelines:

1. The pull request should include tests.
2. If the pull request adds functionality, the docs should be updated. Put your new functionality into a function with a
   docstring, and add the feature to the list in README.md.
3. The pull request should work for Python 3.11, 3.12, 3.13, and 3.14. Tests run in GitHub Actions on every pull request
   to the main branch; make sure they pass for all supported Python versions.

## Tips

To run a subset of tests:

```sh
uv run pytest tests/
```

## Releasing a New Version

1. **Bump the version** and **write the changelog:**
   ```bash
   uv version <version>        # or: uv version --bump minor
   ```
   Then write `CHANGELOG/<version>.md`. See previous entries for the format.
2. **Commit:**
   ```bash
   git add pyproject.toml uv.lock CHANGELOG/
   git commit -m "Release <version>"
   ```
3. **Create and publish the GitHub Release:**
   ```bash
   just release
   ```
   This creates an annotated `v*` tag, pushes it to GitHub, and creates a
   GitHub Release with the changelog contents as release notes. Publishing
   the GitHub Release triggers `.github/workflows/publish.yml`. That workflow
   reruns required CI checks against the release tag, builds the distributions
   once, and publishes those exact artifacts to PyPI only if all checks pass.
   The end-user documentation site is also built with [Zensical](https://zensical.org/) and
   published as part of this Release workflow.

## Code of Conduct

Please note that this project is released with a [Contributor Code of Conduct](CODE_OF_CONDUCT.md). By participating in
this project you agree to abide by its terms.

## DevOps setup and configuration dependencies

This project has several external dependencies related to how it is built, published and distributed.
This all refers to how the project is distributed; all execution of the tool itself is local with no communication
to any servers of any sort, for any reason.

Contributors to this project do not need to take any action related to this section but the details are recorded here
for openness and in the event that the steps ever need to be repeated or adapted to other infrastructure.

The build, etc., dependencies are:

* GitHub for:
    * The source code repository
    * CI/CD via GitHub Actions
    * Hosting the static documentation site (GitHub Pages)
* PyPI for distribution

Regarding PyPI, this workflow requests a short-lived OIDC identity only in its PyPI publish job.
This approach removes the need for a PyPI API token or GitHub Actions secrets in support of publishing to PyPI.

See PyPI's
[Trusted Publishers guide](https://docs.pypi.org/trusted-publishers/) and the
[PyPA GitHub Actions publishing guide](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/).

Supporting the above required these configuration changes, which were performed manually:

* Configure the repo to publish to Pages,
  see [Creating a GitHub Pages Site](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)
    * Manually build and publish a `gh-pages` branch by running `just docs-publish`
    * Make sure the [Pages](https://github.com/sbfeinstein/tunic-language-tool/settings/pages) settings are:
        * Source "Deploy from a branch"
        * Branch "gh-pages" "/(root)"
        * "Enforce HTTPS" is checked
    * After an initial manual publishing of the docs, in the `github-pages` Environment that gets created, add "v*" tags as an allowed entry under "Deployment branches and tags".  This allows the release workflow to publish updated documentation.
* Configure PyPI to support being published to from GitHub Actions
    * In PyPI account or project publishing settings, add a Trusted Publisher for
      owner `sbfeinstein`, repository `op-find-item`, workflow filename
      `publish.yml`, and GitHub Environment `pypi`. For a project not yet created
      on PyPI, add a pending publisher in the account's publishing settings.
    * In GitHub repository settings, create the `pypi` environment, restrict
      deployments to `v*` release tags, and require a reviewer to approve
      deployments.

## Software scaffold

The code for this project was scaffolded using [Cookiecutter](https://github.com/cookiecutter/cookiecutter) and
the [audreyfeldroy/cookiecutter-pypackage](https://github.com/audreyfeldroy/cookiecutter-pypackage) project template.
