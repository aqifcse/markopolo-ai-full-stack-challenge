## Facebook Page Access Token Setup

1. Go to [Facebook Developers](https://developers.facebook.com/):
   - Create or log into your developer account
   - Create a new app (Type: Business)

2. Add Facebook Login to your app:
   - Go to App Dashboard > Products
   - Click '+ Add Product'
   - Select 'Facebook Login'

3. Get App ID and Secret:
   - Go to App Dashboard > Settings > Basic
   - Note down the App ID and App Secret

4. Generate Long-Lived Access Token:
   ```bash
   # Step 1: Get short-lived token
   # Visit: https://developers.facebook.com/tools/explorer/
   # - Select your app
   # - Select "Get User Access Token"
   # - Check permissions: pages_manage_posts, pages_read_engagement, pages_show_list

   # Step 2: Convert to long-lived token
   # Make a GET request (replace with your values):
   https://graph.facebook.com/v17.0/oauth/access_token?
     grant_type=fb_exchange_token&
     client_id={app-id}&
     client_secret={app-secret}&
     fb_exchange_token={short-lived-token}

   # Step 3: Get Page Access Token
   # Make a GET request:
   https://graph.facebook.com/v17.0/me/accounts?access_token={long-lived-user-token}
   ```

5. Update your `.env` file:
   ```bash
   FACEBOOK_APP_ID=your_app_id
   FACEBOOK_APP_SECRET=your_app_secret
   FACEBOOK_ACCESS_TOKEN=your_page_access_token  # Use the page access token from step 4
   ```

6. Restart the application:
   ```bash
   docker-compose down
   docker-compose up --build
   ```

## Verifying Token
You can verify your token using the Graph API Explorer:
1. Visit https://developers.facebook.com/tools/explorer/
2. Paste your token
3. Make a test request to `/me` or `/me/accounts`

## Troubleshooting
- Ensure the token has the required permissions (pages_manage_posts, pages_read_engagement)
- Check if the token is still valid (they can expire)
- Verify the app is properly configured and in development/live mode