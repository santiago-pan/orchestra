#!/usr/bin/env bash
# Publish the library page at https://orchestra.pancarneiro.com
#
# It lives in a private S3 bucket, served through CloudFront. .deploy.env names them:
#   BUCKET=your-private-bucket
#   REGION=eu-central-1
#   DIST_ID=your-distribution-id
#
# Usage: ./deploy.sh   (needs the AWS CLI signed in)
set -euo pipefail
cd "$(dirname "$0")"
if [[ -f .deploy.env ]]; then source ./.deploy.env; fi
: "${BUCKET:?Set BUCKET in .deploy.env}" "${DIST_ID:?Set DIST_ID in .deploy.env}"
export AWS_DEFAULT_REGION="${REGION:-eu-central-1}" AWS_PAGER=""
.venv/bin/python web.py
dest="s3://$BUCKET"
week='public,max-age=604800'
# The page goes last, once everything it asks for is there.
aws s3 sync dist/library/audio "$dest/library/audio" --exclude '.*' --content-type audio/mp4 --cache-control "$week" --only-show-errors
aws s3 sync dist/library/songs "$dest/library/songs" --exclude '.*' --content-type 'text/javascript; charset=utf-8' --cache-control "$week" --only-show-errors
aws s3 sync dist/library/halls "$dest/library/halls" --exclude '.*' --content-type image/jpeg --cache-control "$week" --only-show-errors
aws s3 cp dist/vendor/three/three.min.js "$dest/vendor/three/three.min.js" --content-type 'text/javascript; charset=utf-8' --cache-control "$week" --only-show-errors
aws s3 cp dist/vendor/three/LICENSE "$dest/vendor/three/LICENSE" --content-type 'text/plain; charset=utf-8' --only-show-errors
aws s3 cp dist/credits.txt "$dest/credits.txt" --content-type 'text/plain; charset=utf-8' --cache-control no-cache --only-show-errors
aws s3 cp dist/sitemap.xml "$dest/sitemap.xml" --content-type 'application/xml; charset=utf-8' --cache-control no-cache --only-show-errors
aws s3 cp dist/robots.txt "$dest/robots.txt" --content-type 'text/plain; charset=utf-8' --cache-control no-cache --only-show-errors
aws s3 cp dist/icon.svg "$dest/icon.svg" --content-type image/svg+xml --cache-control "$week" --only-show-errors
aws s3 cp dist/icon-180.png "$dest/icon-180.png" --content-type image/png --cache-control "$week" --only-show-errors
aws s3 cp dist/share.jpg "$dest/share.jpg" --content-type image/jpeg --cache-control 'public,max-age=86400' --only-show-errors
aws s3 cp dist/index.html "$dest/index.html" --content-type 'text/html; charset=utf-8' --cache-control 'no-cache,max-age=0,must-revalidate' --only-show-errors
# Each song's own address, such as /brahms-3
for page in dist/pages/*.html; do
  aws s3 cp "$page" "$dest/$(basename "$page" .html)" --content-type 'text/html; charset=utf-8' --cache-control 'no-cache,max-age=0,must-revalidate' --only-show-errors
done
aws cloudfront create-invalidation --distribution-id "$DIST_ID" --paths '/*' --query 'Invalidation.Id' --output text
echo 'Published. CloudFront needs a minute or so to show it everywhere.'
