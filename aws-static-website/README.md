# AWS Static Website Deployment

A responsive static website suitable for hosting in Amazon S3 and distributing through Amazon CloudFront.

## Deploy
1. Create an S3 bucket in your chosen AWS Region.
2. Upload `index.html`, `styles.css` and `script.js`.
3. For a production setup, keep the bucket private and configure CloudFront Origin Access Control (OAC).
4. Set the CloudFront default root object to `index.html`.
5. Attach an ACM certificate in us-east-1, add your domain with Route 53 (if applicable), and configure HTTPS redirect.
6. Configure cache policies and invalidate changed paths when needed.

Do not enable public bucket access for the recommended CloudFront OAC architecture. AWS resources are not created by this repository; deployment and any associated charges require your AWS account.
