# Retrieval check

Embedding model: `nomic-embed-text` · Vector DB: Chroma · Metric: cosine distance (lower = closer) · Top 5 chunks per question

## Question 1

```text
Q: My embedded web app inside Discord gets blocked by the browser's Content Security Policy whenever it tries to fetch data from my external backend API. Why is this happening and how do I fix it?
  1. 0.274  Building Your First Activity in Discord > Step 5: Authorizing & authenticating users > Calling external resources from your activity
     Before we call your backend activity server, we need to be aware of the Discord proxy and understand how to avoid any Content Security Policy (CSP) issues. Learn more about this topic in the guides fo...
  2. 0.285  User Actions > Open External Link
     Implement user interactions and actions in Discord Activities. Since Activities are sandboxed, your app will need to perform a command in order for users to launch any external links. Users will be pr...
  3. 0.297  Networking > Using External Resources (part 1/2)
     Activities in Discord are "sandboxed" via a Discord proxy. This is done to hide the users' IP addresses as well as block URLs from known malicious endpoints. To achieve this, the Discord Developer Por...
  4. 0.297  Local Development > Run Your Application Locally > URL Mapping (part 1/3)
     Activities in Discord are "sandboxed" via a Discord proxy. This is done to hide the users' IP addresses, your application's IP addresses, and to block URLs from known malicious endpoints. As an applic...
  5. 0.298  Networking > Security Considerations
     #### Trusting Client Data Do not trust data coming from the Discord client as truth. It's fine to use this data in your application locally, but assume any data coming from the Discord Client could be...
```

## Question 2

```text
Q: What is the Gateway Close Event code for Invalid Shard, and can you reconnect?
  1. 0.383  Multiplayer Experience > Preventing unwanted activity sessions > Validating Proxy Request Headers (part 2/3)
     ```js const nacl = require("tweetnacl"); // Your public key can be found on your application in the Developer Portal const PUBLIC_KEY = "APPLICATION_PUBLIC_KEY"; const signature = req.get("X-Signature...
  2. 0.388  Multiplayer Experience > Preventing unwanted activity sessions > Validating Proxy Request Headers (part 3/3)
     ```py import json import base64 import time from nacl.signing import VerifyKey from nacl.exceptions import BadSignatureError # Your public key can be found on your application in the Developer Portal ...
  3. 0.395  Hosting a Reddit API Discord app on Cloudflare Workers > Code deep dive (part 1/3)
     Most of the interesting code in this app lives in `src/server.js`. Cloudflare Workers require exposing a `fetch` function, which is called as the entry point for each request. This code will largely d...
  4. 0.410  Hosting a Reddit API Discord app on Cloudflare Workers > Code deep dive (part 3/3)
     ```js /** * Main route for all requests sent from Discord. All incoming messages will * include a JSON payload described here: * /developers/docs/interactions/receiving-and-responding#interaction-obje...
  5. 0.413  Production Readiness > Handling Rate Limits
     Be sure network requests made by your application's client and server will be able to respect Discord API's rate limiting as described here. See [this implementation in the Activity Starter project](h...
```

## Question 3

```text
Q: What are Linked Roles in Discord?
  1. 0.123  Configuring App Metadata for Linked Roles
     Tutorial for setting up role connection metadata to link external app data with Discord roles. Linked roles are a type of role in Discord that requires a user to connect to 3rd-party services and meet...
  2. 0.234  Configuring App Metadata for Linked Roles > Trying it out > Acquiring the role
     To acquire your newly created role, click the server name in the upper left corner of the screen, and select `Linked Roles`. Click on your role, and it will present the opportunity to connect your acc...
  3. 0.245  Configuring App Metadata for Linked Roles > Registering your metadata schema
     As a one-time step, you must tell Discord which metadata fields you are going to allow admins to use for linked roles associated with your app. To configure connection metadata for your app, you'll ca...
  4. 0.264  Configuring App Metadata for Linked Roles > Running your app
     All of the code used in the example app can be found in the [GitHub repository](https://github.com/discord/linked-roles-sample)....
  5. 0.269  Configuring App Metadata for Linked Roles > Tips & Tricks > Token storage
     This app largely relies on Discord's OAuth2 implementation to obtain access tokens. This model of user based authentication relies on storing refresh tokens, and using them to acquire access tokens. T...
```

## Question 4

```text
Q: Give me the .env variables needed for the Linked Roles tutorial
  1. 0.232  Configuring App Metadata for Linked Roles > Running your app > Configure your app (part 1/2)
     There's already some code in your `server.js` file, but you’ll need your app’s token and ID to make requests. All of your credentials can be stored directly in the `.env` file. Warning: It bears repea...
  2. 0.245  Configuring App Metadata for Linked Roles
     Tutorial for setting up role connection metadata to link external app data with Discord roles. Linked roles are a type of role in Discord that requires a user to connect to 3rd-party services and meet...
  3. 0.251  Configuring App Metadata for Linked Roles > Trying it out > Creating the linked role
     To try out the app, we'll create a linked role in a server where you have admin permissions. Open up the **Server Settings**, select **Roles**, and click on `Create Role`. Give the role a name, save i...
  4. 0.258  Configuring App Metadata for Linked Roles > Trying it out > Acquiring the role
     To acquire your newly created role, click the server name in the upper left corner of the screen, and select `Linked Roles`. Click on your role, and it will present the opportunity to connect your acc...
  5. 0.274  Configuring App Metadata for Linked Roles > Running your app > Configure your app (part 2/2)
     Go to the [General Information tab](https://discord.com/developers/applications/select/information) in the developer portal, and scroll down to the `Linked Roles Verification Url` field. Paste the bas...
```
