#!/bin/sh
# Rebuild the hostable website folder.
set -e
for f in examples/*.json; do python3 skills/animated-html-presentation/scripts/build.py $f -o ${f%.json}.html >/dev/null; done
for f in examples/templates/*.json; do python3 skills/animated-html-presentation/scripts/build.py $f -o ${f%.json}.html >/dev/null; done
python3 skills/animated-html-presentation/scripts/build.py --studio -o skills/animated-html-presentation/assets/studio.html >/dev/null
cp examples/*.html site/demos/
cp skills/animated-html-presentation/assets/studio.html site/
rm -f dist/*.zip; (cd skills && zip -qr ../dist/animated-html-presentation.zip animated-html-presentation -x '*__pycache__*')
cp dist/animated-html-presentation.zip site/
