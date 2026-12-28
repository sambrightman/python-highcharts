#!/bin/sh
# Print the changelog's text for a tag such as v0.5.0. Fail if the tag does not
# match the package's version, or the changelog has no dated entry for it.
set -eu
cd "$(dirname "$0")/.."

version=${1#v}
package=$(python3 -c 'exec(open("highcharts/version.py").read()); print(__version__)')
if [ "$version" != "$package" ]; then
    echo "The tag is for $version, but highcharts/version.py has $package" >&2
    exit 1
fi

if ! grep -qE "^## $version \([0-9]{4}-[0-9]{2}-[0-9]{2}\)$" CHANGELOG.md; then
    echo "CHANGELOG.md needs a heading like: ## $version (2027-01-31)" >&2
    exit 1
fi

awk -v heading="## $version " '
    /^## / { found = index($0, heading) == 1; next }
    found' CHANGELOG.md
