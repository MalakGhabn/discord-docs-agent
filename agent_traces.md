# Agent traces

Model: `qwen3:14b` · Embeddings: `nomic-embed-text` · Top 5 chunks per search

## 1. Docs only: CSP

```text
================================[1m Human Message [0m=================================

My embedded web app inside Discord gets blocked by the browser's Content Security Policy whenever it tries to fetch data from my external backend API. Why is this happening and how do I fix it?
==================================[1m Ai Message [0m==================================
Tool Calls:
  search_discord_docs (ab1886a7-621e-476f-932d-5e94a40f9a3d)
 Call ID: ab1886a7-621e-476f-932d-5e94a40f9a3d
  Args:
    query: Content Security Policy (CSP) and external API requests in embedded web apps
=================================[1m Tool Message [0m=================================
Name: search_discord_docs

Section: Building Your First Activity in Discord > Step 5: Authorizing & authenticating users > Calling external resources from your activity
URL: https://discord.com/developers/docs/activities/building-an-activity
Before we call your backend activity server, we need to be aware of the Discord proxy and understand how to avoid any Content Security Policy (CSP) issues.

Learn more about this topic in the guides for Constructing a Full URL and Using External Resources.

---

Section: Networking > Using External Resources (part 2/2)
URL: https://discord.com/developers/docs/activities/development-guides/networking
```javascript
import {patchUrlMappings} from '@discord/embedded-app-sdk';
const isProd = process.env.NODE_ENV === 'production'; // Actual dev/prod env check may vary for you

async function setupApp() {
  if (isProd) {
    patchUrlMappings([{prefix: '/foo', target: 'foo.com'}]);
  }
  // start app initialization after this....
}
```

Note:
Note: `patchUrlMappings` is modifying your browser's `fetch`, `WebSocket`, and `XMLHttpRequest.prototype.open` global variables. Depending on the library, you may see side effects from using this helper function. It should be used only when necessary.

---

---

Section: Local Development > Run Your Application Locally > URL Mapping (part 3/3)
URL: https://discord.com/developers/docs/activities/development-guides/local-development
| ✅ DO                                                        | ❌ DON'T                                                         |
|--------------------------------------------------------------|------------------------------------------------------------------|
| Requests mapped correctly                                    | Requests to /foo/bar will incorrectly be sent to `foo.com`       |
| [Image: url-mapping-do.png] | [Image: url-mapping-dont.png] |

#### Exceptions

The aforementioned "sandbox" is enforced by a [Content Security Policy (CSP)](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP). We have some notable exceptions to our CSP, meaning application clients may make requests to these URLs without hitting the proxy and therefore without establishing mappings. Notable exceptions include:

- `https://discord.com/api/`
- `https://canary.discord.com/api/`
- `https://ptb.discord.com/api/`
- `https://cdn.discordapp.com/attachments/`
- `https://cdn.discordapp.com/avatars/`
- `https://cdn.discordapp.com/icons/`
- `https://media.discordapp.net/attachments/`
- `https://media.discordapp.net/avatars/`
- `https://media.discordapp.net/icons/`

---

---

Section: Networking > Using External Resources (part 1/2)
URL: https://discord.com/developers/docs/activities/development-guides/networking
Activities in Discord are "sandboxed" via a Discord proxy. This is done to hide the users' IP addresses as well as block URLs from known malicious endpoints. To achieve this, the Discord Developer Portal has a section for configuring URL Mappings for your application.

One edge-case of URL mappings is that third-party NPM modules or other resources may reference external (non-sandboxed) urls.

For example, if your application has an npm module that attempts to make an http request to https://foo.library.com, the request will fail with a `blocked:csp` error.

To get around this limitation there are several options to consider:

- Fork the library (to use mapped urls)
- Utilize a post-install utility such as [patch-package](https://www.npmjs.com/package/patch-package)
- Use our Embedded App SDK's `patchUrlMappings` API

In the above scenario, we recommend using the `patchUrlMappings` API, as it will allow a smooth transition from the non-sandboxed dev environment to the production environment.

This method call takes an array of "mappings" which will transform any external network requests to the mappings you've defined.

See the example below:

- In this example, imagine you have a third-party library which makes an HTTP request to foo.com
- In the developer portal, create a mapping like this: `/foo` -> `foo.com`
- Then in your code, when initializing the SDK, you will make a function call.

---

Section: Networking > Security Considerations
URL: https://discord.com/developers/docs/activities/development-guides/networking
#### Trusting Client Data

Do not trust data coming from the Discord client as truth. It's fine to use this data in your application locally, but assume any data coming from the Discord Client could be falsified. That includes data about the current user, their nitro status, their current channel, etc. If you need this information in a trusted manner, contact Discord API directly from your application's server, with the user token you received from completing the OAuth2 flow.

Furthermore, data coming from the Discord client is not sanitized beforehand.  Things like usernames and channel names are arbitrary user input.  Make sure to sanitize these strings or use `.textContent` (for example) to display them safely in your UI.

#### Using Cookies

To set a cookie for your activity to use in network requests through the proxy, make sure the cookie's domain matches your app's full `{clientId}.discordsays.com` domain. You will also need to explicitly set `SameSite=None Partitioned` on the cookie. `SameSite=None` is needed as browsers refuse to store or send cookies with higher restriction levels for any navigation within an iframe. `Partitioned` then limits the use of that cookie to only Discord's iframes.

Rest assured: other activities will not be able to make requests with your activity's cookie, thanks to the Content Security Policy (CSP) limiting requests only to your own app's proxy.
==================================[1m Ai Message [0m==================================

Your embedded web app is blocked by the browser's Content Security Policy (CSP) because Discord enforces a sandboxed environment for embedded activities. This sandboxing is done via a proxy, and it blocks external requests unless they are explicitly mapped through the `patchUrlMappings` API provided by the Embedded App SDK.

### How to Fix It

To allow your app to make requests to your external backend API, you need to use the `patchUrlMappings` function to define a mapping for your API's domain. Here's an example:

```javascript
import { patchUrlMappings } from '@discord/embedded-app-sdk';

const isProd = process.env.NODE_ENV === 'production'; // Adjust based on your environment

async function setupApp() {
  if (isProd) {
    patchUrlMappings([{ prefix: '/api', target: 'your-external-api.com' }]);
  }
  // Continue with the rest of your app initialization
}
```

This will ensure that any request made to `/api` in your app is redirected to `your-external-api.com`, bypassing the CSP restrictions.

### Additional Notes

- The `patchUrlMappings` function modifies global variables like `fetch`, `WebSocket`, and `XMLHttpRequest.prototype.open`. Be cautious of potential side effects from third-party libraries.
- This method is recommended for transitioning smoothly from a non-sandboxed development environment to a production environment.

For more details, refer to the [Discord documentation on using external resources](https://discord.com/developers/docs/activities/development-guides/networking).
```

## 2. Docs only: Invalid Shard (not indexed)

```text
================================[1m Human Message [0m=================================

What is the Gateway Close Event code for Invalid Shard, and can you reconnect?
==================================[1m Ai Message [0m==================================
Tool Calls:
  search_discord_docs (b0a0a957-7677-4654-8cc0-db063ce7ccf9)
 Call ID: b0a0a957-7677-4654-8cc0-db063ce7ccf9
  Args:
    query: Gateway Close Event code for Invalid Shard
=================================[1m Tool Message [0m=================================
Name: search_discord_docs

Section: Multiplayer Experience > Preventing unwanted activity sessions > Validating Proxy Request Headers (part 3/3)
URL: https://discord.com/developers/docs/activities/development-guides/multiplayer-experience
```py
import json
import base64
import time
from nacl.signing import VerifyKey
from nacl.exceptions import BadSignatureError

# Your public key can be found on your application in the Developer Portal
PUBLIC_KEY = 'APPLICATION_PUBLIC_KEY'

verify_key = VerifyKey(bytes.fromhex(PUBLIC_KEY))

signature = request.headers["X-Signature-Ed25519"]
timestamp = request.headers["X-Signature-Timestamp"]
payload = request.headers["X-Discord-Proxy-Payload"]

# Decode the base64 payload
payload_bytes = base64.b64decode(payload)
payload_string = payload_bytes.decode('utf-8')
payload_data = json.loads(payload_string)

# Verify timestamp matches payload
if str(payload_data['created_at']) != timestamp:
    abort(401, 'invalid request timestamp')

# Check if token has expired
if payload_data['expires_at'] < int(time.time()):
    abort(401, 'expired proxy token')

try:
    verify_key.verify(payload_bytes, bytes.fromhex(signature))
except BadSignatureError:
    abort(401, 'invalid request signature')
```

Proxy authentication is entirely optional and provided as an additional security layer for apps that choose to implement it.

In the below flow diagram, we show how the server can deliver the activity website, only for valid users in a valid activity instance:

[Image: activity-instance-validation]

---

Section: Multiplayer Experience > Preventing unwanted activity sessions > Validating Proxy Request Headers (part 2/3)
URL: https://discord.com/developers/docs/activities/development-guides/multiplayer-experience
```js
const nacl = require("tweetnacl");

// Your public key can be found on your application in the Developer Portal
const PUBLIC_KEY = "APPLICATION_PUBLIC_KEY";

const signature = req.get("X-Signature-Ed25519");
const timestamp = req.get("X-Signature-Timestamp");
const payload = req.get("X-Discord-Proxy-Payload");

// Decode the base64 payload
const payloadBytes = Buffer.from(payload, "base64");
const payloadString = payloadBytes.toString("utf-8");
const payloadData = JSON.parse(payloadString);

// Verify timestamp matches payload
if (payloadData.created_at.toString() !== timestamp) {
    return res.status(401).end("invalid request timestamp");
}

// Check if token has expired
if (payloadData.expires_at < Math.floor(Date.now() / 1000)) {
    return res.status(401).end("expired proxy token");
}

// Verify the signature using tweetnacl
const isVerified = nacl.sign.detached.verify(
    payloadBytes,
    Buffer.from(signature, "base64"),
    Buffer.from(PUBLIC_KEY, "hex")
);

if (!isVerified) {
    return res.status(401).end("invalid request signature");
}
```

**Python**

---

Section: Hosting a Reddit API Discord app on Cloudflare Workers > Code deep dive (part 1/3)
URL: https://discord.com/developers/docs/tutorials/hosting-on-cloudflare-workers
Most of the interesting code in this app lives in `src/server.js`. Cloudflare Workers require exposing a `fetch` function, which is called as the entry point for each request. This code will largely do two things for us: validate the request is valid and actually came from Discord, and hand the request over to a router to help give us a little more control over execution.

```js
export default {
  /**
   * Every request to a worker will start in the `fetch` method.
   * Verify the signature with the request, and dispatch to the router.
   * @param {*} request A Fetch Request object
   * @param {*} env A map of key/value pairs with env vars and secrets from the cloudflare env.
   * @returns
   */
  async fetch(request, env) {
    if (request.method === 'POST') {
      // Using the incoming headers, verify this request actually came from discord.
      const signature = request.headers.get('x-signature-ed25519');
      const timestamp = request.headers.get('x-signature-timestamp');
      const body = await request.clone().arrayBuffer();
      const isValidRequest = verifyKey(
        body,
        signature,
        timestamp,
        env.DISCORD_PUBLIC_KEY
      );
      if (!isValidRequest) {
        console.error('Invalid Request');
        return new Response('Bad request signature.', { status: 401 });
      }
    }

    // Dispatch the request to the appropriate route
    return router.handle(request, env);
  },
};
```

---

Section: Developing A User-Installable App > Step 1: Creating an App > Add Guild Members intent
URL: https://discord.com/developers/docs/tutorials/developing-a-user-installable-app
The sample app fetches members in the server when constructing a fake game leaderboard. Getting server members requires a special permission called a privileged intent, so we'll add that to our app.

Go to the **Bot** page and find the **Privileged Gateway Intents** section. Toggle "Server Member Intent" to be active.

---

Section: User Actions > Open Invite Dialog
URL: https://discord.com/developers/docs/activities/development-guides/user-actions
Getting an Application Channel Invite, as outlined in these docs, is not granted by any OAuth scopes. Nonetheless, the `openInviteDialog` command is available via the SDK. This command opens the Application Channel Invite UI within the discord client without requiring additional OAuth scopes.

This command returns an error when called from DM (Direct Message) contexts, so should only be called in Guild Voice or Text Channels. Similarly, this command returns an error if the user has invalid permissions for the channel, so using `getChannelPermissions` (requires OAuth scope `'guilds.members.read'`) is highly recommended.

#### Usage
```javascript
import {DiscordSDK, Permissions, PermissionUtils} from '@discord/embedded-app-sdk';
const discordSdk = new DiscordSDK(clientId);
await discordSdk.ready();

try {
  const {permissions} = await discordSdk.commands.getChannelPermissions();
  if (PermissionUtils.can(Permissions.CREATE_INSTANT_INVITE, permissions)) {
    await discordSdk.commands.openInviteDialog();
    // successfully opened dialog
  } else {
    console.warn('User does not have CREATE_INSTANT_INVITE permissions');
  }
} catch (err) {
  // failed to fetch permissions or open dialog
  console.warn(err.message);
}
```

User Experience

[Image: Invite Dialog UI]

Users will see a modal inside the Discord app allowing them to send an invite to a channel, friend, or copy an invite link to share manually.

---
==================================[1m Ai Message [0m==================================

The search results do not directly address the Gateway Close Event code for "Invalid Shard" or whether reconnection is possible. For detailed information on Gateway Close Event codes, including "Invalid Shard," you may need to consult the full Discord API documentation at [https://discord.com/developers/docs](https://discord.com/developers/docs).
```

## 3. Time only: today's date

```text
================================[1m Human Message [0m=================================

What's today's date?
==================================[1m Ai Message [0m==================================
Tool Calls:
  get_time (5a406b30-447b-4494-8c1a-9d70b514635b)
 Call ID: 5a406b30-447b-4494-8c1a-9d70b514635b
  Args:
    timezone: Africa/Cairo
=================================[1m Tool Message [0m=================================
Name: get_time

Friday 11 December 2026, 00:15:41
==================================[1m Ai Message [0m==================================

Today's date is **Friday, 11 December 2026**.
```

## 4a. Multi-turn, Turn 1: Linked Roles

```text
================================[1m Human Message [0m=================================

What are Linked Roles in Discord?
==================================[1m Ai Message [0m==================================
Tool Calls:
  search_discord_docs (8557098d-1d51-4aba-92a5-2459fe1f02ab)
 Call ID: 8557098d-1d51-4aba-92a5-2459fe1f02ab
  Args:
    query: Linked Roles in Discord
=================================[1m Tool Message [0m=================================
Name: search_discord_docs

Section: Configuring App Metadata for Linked Roles
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
Tutorial for setting up role connection metadata to link external app data with Discord roles.

Linked roles are a type of role in Discord that requires a user to connect to 3rd-party services and meet defined criteria. A role's criteria could just include the user connecting to that service, but it's often more narrow—like having a verified account, having certain stats, or having more than a certain number of followers.

Apps can define their own role connection metadata, which admins can use to configure linked roles in servers where that app is installed. Apps must also set up an OAuth2 flow to allow users to authenticate and grant the required `role_connections.write` scope.

This tutorial walks through building a Discord app in JavaScript with linked roles support.

Note:
All of the sample code used in this tutorial can be found in the [`linked-roles-sample` GitHub repo](https://github.com/discord/linked-roles-sample)

---

---

Section: Configuring App Metadata for Linked Roles > Trying it out > Acquiring the role
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
To acquire your newly created role, click the server name in the upper left corner of the screen, and select `Linked Roles`. Click on your role, and it will present the opportunity to connect your account.

Note:
When you connect your account, one of the scopes requested in the OAuth flow is `role_connections.write`, which is required for an app to update a user's role connection information.

[Image: Connect accounts]

Click on the linked role criteria. This should lead to the Discord OAuth2 consent screen. Click `Authorize`, and then return to Discord.

[Image: Consent Dialog]

After returning to Discord, you should see your account granted the linked role.

[Image: Connected]

Finally, create a new private channel, and add the new linked role.

---

Section: Configuring App Metadata for Linked Roles > Registering your metadata schema
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
As a one-time step, you must tell Discord which metadata fields you are going to allow admins to use for linked roles associated with your app.

To configure connection metadata for your app, you'll call the PUT /users/@me/applications/&lt;application_id&gt;/role-connection method with application connection role metadata. In the sample app, this is handled in [`src/register.js`](https://github.com/discord/linked-roles-sample/blob/main/src/register.js), and can be run via the command line.

Go back to Glitch, click the **terminal** tab, and run the following command:
```
$ node src/register.js
```

[Image: Register Metadata Schema]

[Configuring App Metadata for Linked Roles > Trying it out]
Now that you've built your app, let's give it a try both from the server owner and the user's perspective.

---

Section: Configuring App Metadata for Linked Roles > Running your app > Configure your app (part 2/2)
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
Go to the [General Information tab](https://discord.com/developers/applications/select/information) in the developer portal, and scroll down to the `Linked Roles Verification Url` field. Paste the base URL to your Glitch app, add the `/linked-role` route, then save.

Note:
For the Glitch project used in the screenshots, the verification URL would be `https://adjoining-crawling-yamamomo.glitch.me/linked-role`

[Image: Verify endpoint]

Finally, to generate a unique cookie secret, go back to Glitch, and click on the `Terminal` tab. Run the following commands:

```
$ node
crypto.randomUUID()
```

Copy the randomly generated UUID, and paste it into your `.env` as `COOKIE_SECRET`. Your `.env` should look something like this:

```
DISCORD_CLIENT_ID: <your OAuth2 client Id>
DISCORD_CLIENT_SECRET: <your OAuth2 client secret>
DISCORD_TOKEN: <your bot token>
DISCORD_REDIRECT_URI: https://<your-project-name>.glitch.me/discord-oauth-callback
COOKIE_SECRET: <random generated UUID>
```

---

Section: Using Community Invites > Understanding Community Invites Features > Role Assignment
URL: https://discord.com/developers/docs/tutorials/using-community-invites
When using the API, the `role_ids` parameter lets you specify one or more Discord roles that will be automatically assigned when a player accepts the invite. No manual role management needed.

**Example use cases:**

- Giving roles to supporters
- Giving roles related to characters or achievements from your game
- Giving roles that have permissions to access channels

Note:
Once a user accepts an invite and receives the roles, those roles remain even after the invite expires or is deleted. You'll need to remove roles manually (via a bot or Discord's interface).
==================================[1m Ai Message [0m==================================

Linked Roles in Discord are a type of role that requires users to connect to third-party services and meet specific criteria. These criteria can range from simply connecting to a service to more specific conditions, such as having a verified account, certain stats, or a minimum number of followers.

To set up Linked Roles, apps must define their own role connection metadata, which server admins can use to configure linked roles. Additionally, apps must set up an OAuth2 flow to allow users to authenticate and grant the required `role_connections.write` scope.

For more details, you can refer to the following sections in the Discord developer documentation:

1. [Configuring App Metadata for Linked Roles](https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles)
2. [Using Community Invites > Understanding Community Invites Features > Role Assignment](https://discord.com/developers/docs/tutorials/using-community-invites)
```

## 4b. Multi-turn, Turn 2: .env variables with a date header

```text
================================[1m Human Message [0m=================================

Give me the .env variables needed for that tutorial, with a comment header containing today's date.
==================================[1m Ai Message [0m==================================
Tool Calls:
  get_time (e57c7569-0025-4910-8d82-bb689eb442d8)
 Call ID: e57c7569-0025-4910-8d82-bb689eb442d8
  Args:
    timezone: Africa/Cairo
=================================[1m Tool Message [0m=================================
Name: get_time

Friday 11 December 2026, 00:16:08
==================================[1m Ai Message [0m==================================
Tool Calls:
  search_discord_docs (aae88ca7-9e11-4445-a845-784d404c15e9)
 Call ID: aae88ca7-9e11-4445-a845-784d404c15e9
  Args:
    query: .env variables for Linked Roles tutorial
=================================[1m Tool Message [0m=================================
Name: search_discord_docs

Section: Configuring App Metadata for Linked Roles
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
Tutorial for setting up role connection metadata to link external app data with Discord roles.

Linked roles are a type of role in Discord that requires a user to connect to 3rd-party services and meet defined criteria. A role's criteria could just include the user connecting to that service, but it's often more narrow—like having a verified account, having certain stats, or having more than a certain number of followers.

Apps can define their own role connection metadata, which admins can use to configure linked roles in servers where that app is installed. Apps must also set up an OAuth2 flow to allow users to authenticate and grant the required `role_connections.write` scope.

This tutorial walks through building a Discord app in JavaScript with linked roles support.

Note:
All of the sample code used in this tutorial can be found in the [`linked-roles-sample` GitHub repo](https://github.com/discord/linked-roles-sample)

---

---

Section: Configuring App Metadata for Linked Roles > Running your app > Configure your app (part 1/2)
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
There's already some code in your `server.js` file, but you’ll need your app’s token and ID to make requests. All of your credentials can be stored directly in the `.env` file.

Warning:
It bears repeating that you should never check any credentials or secrets into source control. The getting started project's `.gitignore` comes pre-loaded with `.env` to prevent it.

First, copy your bot user’s token from earlier and paste it in the `DISCORD_TOKEN` variable in your `.env` file.

Next, navigate to your [app settings in the developer portal](https://discord.com/developers/applications), and navigate to [OAuth2 -> General](https://discord.com/developers/applications/select/oauth2). Copy the Client ID and Client Secret for your application, and paste the values as `DISCORD_CLIENT_ID` and `DISCORD_CLIENT_SECRET` in your `.env`.

[Image: Configure OAuth2]

Now, we need to set the Redirect URL that will be used for our OAuth2 flow. Go back to Glitch, and click the `Share` button for your project. Copy the public live URL for your app:

[Image: Glitch Share]

Go back to the [OAuth2 -> General](https://discord.com/developers/applications/select/oauth2) tab in the Discord developer portal, and add a new redirect for your app using the Glitch URL and the `/discord-oauth-callback` route. Copy this URL, then paste it as `DISCORD_REDIRECT_URI` in your `.env`.

---

Section: Configuring App Metadata for Linked Roles > Trying it out > Creating the linked role
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
To try out the app, we'll create a linked role in a server where you have admin permissions. Open up the **Server Settings**, select **Roles**, and click on `Create Role`.

Give the role a name, save it, then click on `Links`. Click the `Add requirement` button, and you should see your bot in the list of available Apps. Click on it, and you will see a setup screen where you can configure specific criteria for your role.

[Image: Verification Setup]

---

Section: Configuring App Metadata for Linked Roles > Trying it out > Acquiring the role
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
To acquire your newly created role, click the server name in the upper left corner of the screen, and select `Linked Roles`. Click on your role, and it will present the opportunity to connect your account.

Note:
When you connect your account, one of the scopes requested in the OAuth flow is `role_connections.write`, which is required for an app to update a user's role connection information.

[Image: Connect accounts]

Click on the linked role criteria. This should lead to the Discord OAuth2 consent screen. Click `Authorize`, and then return to Discord.

[Image: Consent Dialog]

After returning to Discord, you should see your account granted the linked role.

[Image: Connected]

Finally, create a new private channel, and add the new linked role.

---

Section: Configuring App Metadata for Linked Roles > Running your app > Configure your app (part 2/2)
URL: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
Go to the [General Information tab](https://discord.com/developers/applications/select/information) in the developer portal, and scroll down to the `Linked Roles Verification Url` field. Paste the base URL to your Glitch app, add the `/linked-role` route, then save.

Note:
For the Glitch project used in the screenshots, the verification URL would be `https://adjoining-crawling-yamamomo.glitch.me/linked-role`

[Image: Verify endpoint]

Finally, to generate a unique cookie secret, go back to Glitch, and click on the `Terminal` tab. Run the following commands:

```
$ node
crypto.randomUUID()
```

Copy the randomly generated UUID, and paste it into your `.env` as `COOKIE_SECRET`. Your `.env` should look something like this:

```
DISCORD_CLIENT_ID: <your OAuth2 client Id>
DISCORD_CLIENT_SECRET: <your OAuth2 client secret>
DISCORD_TOKEN: <your bot token>
DISCORD_REDIRECT_URI: https://<your-project-name>.glitch.me/discord-oauth-callback
COOKIE_SECRET: <random generated UUID>
```
==================================[1m Ai Message [0m==================================

```
# 11 December 2026
DISCORD_CLIENT_ID: <your OAuth2 client Id>
DISCORD_CLIENT_SECRET: <your OAuth2 client secret>
DISCORD_TOKEN: <your bot token>
DISCORD_REDIRECT_URI: https://<your-project-name>.glitch.me/discord-oauth-callback
COOKIE_SECRET: <random generated UUID>
```
```

## 5. No tool: greeting

```text
================================[1m Human Message [0m=================================

Hi, what can you help me with?
==================================[1m Ai Message [0m==================================

Hello! I can help you with building and understanding Discord Activities and related tutorials. For example, I can assist with topics like setting up an Activity, working with the Embedded App SDK, handling networking, or understanding how to use URL mappings and the Content Security Policy (CSP). I can also help with tutorials on Linked Roles, user-installable apps, or hosting on Cloudflare Workers. Let me know what you need!
```

## B1. Bonus 1: answer with screenshots

```text
================================[1m Human Message [0m=================================

How do I set up a URL mapping for my Activity in the Developer Portal?
==================================[1m Ai Message [0m==================================
Tool Calls:
  search_discord_docs (0077cff1-1b72-40db-af63-00b2441a2ec4)
 Call ID: 0077cff1-1b72-40db-af63-00b2441a2ec4
  Args:
    query: How do I set up a URL mapping for my Activity in the Developer Portal?
=================================[1m Tool Message [0m=================================
Name: search_discord_docs

Section: Building Your First Activity in Discord > Step 4: Running your app in Discord > Set up your Activity URL Mapping
URL: https://discord.com/developers/docs/activities/building-an-activity
Because Activities are in a sandbox environment and go through the Discord proxy, you'll need to add a public URL mapping to serve your application and make external requests in your Activity. Since we're developing locally, we'll use the public endpoint we just set up.

Back in your app's settings, click on the [**URL Mappings** page](https://discord.com/developers/applications/select/embedded/url-mappings) under **Activities** on the left-hand sidebar. Enter the URL you generated from `cloudflared` in the previous step.

[Image: Configuring your URL Mapping]

| PREFIX | TARGET                                  |
|--------|-----------------------------------------|
| `/`    | `funky-jogging-bunny.trycloudflare.com` |

Read details about URL Mapping in the development guide.

---

Section: Local Development > Run Your Application Locally > URL Mapping (part 1/3)
URL: https://discord.com/developers/docs/activities/development-guides/local-development
Activities in Discord are "sandboxed" via a Discord proxy. This is done to hide the users' IP addresses, your application's IP addresses, and to block URLs from known malicious endpoints. As an application owner, you can configure the proxy to allow network requests to external endpoints.

Because your application is "sandboxed", it will be unable to make network requests to external URLs. Let's say you want request `https://some-api.com`. To enable reaching this url from inside your application, you will create a new url mapping, with the `PREFIX` set to
`/api` and `TARGET` set to `some-api.com`. Now you can make requests to `/api` from inside of your application, which will be forwarded, via Discord's proxy to `some-api.com`.

#### How to set a URL Mapping

To add or modify your application's URL mappings, click on [Activities -> URL Mappings](https://discord.com/developers/applications/select/embedded/url-mappings) and set the prefix and target values for each mapping as needed.

[Image: Configuring your URL Mapping]

#### Prefix/Target formatting rules

---

Section: Local Development > Run Your Application Locally > Running Your Application Through A Network Tunnel (part 2/2)
URL: https://discord.com/developers/docs/activities/development-guides/local-development
In the Discord Developer Portal, update the Application URL mapping for `/` url to `funky-jogging-bunny.trycloudflare.com` to match your network tunnel address and save your changes.

[Image: Configuring your URL Mapping]

Warning:
If you do not own the URL that you are using to host the application (i.e. ngrok's free tier), someone else could claim that domain and host a malicious site in its place. Please be aware of these risks, and if you have to use a domain you do not own, be sure to reset your URL mapping when you are done using the tunnel.

Follow the instructions for Launching your Application from the Discord Client. Application URL Override should not be enabled.

---

Section: Local Development > Run Your Application Locally > URL Mapping (part 2/3)
URL: https://discord.com/developers/docs/activities/development-guides/local-development
- URL mappings can utilize any url protocol, (https, wss, ftp, etc...), which is why the URL target should not include a protocol. For example, for a URL target, do not put `https://your-url.com`, instead, omit `https://` and use `your-url.com`.
- Parameter matching can be used to help map external domain urls. For example, if an external url has many subdomains, such as `foo.google.com`, `bar.google.com`, then you could use the following mapping:
| PREFIX                | TARGET                   |
|-----------------------|--------------------------|
| `/google/{subdomain}` | `{subdomain}.google.com` |
- Targets must point to a directory; setting a target to a file (e.g. `example.com/index.html`) is unsupported and may lead to unexpected behavior.
- Because of how URL globbing works, if you have multiple prefix urls with the same initial path, you must place the shortest of the prefix paths last in order for each url mapping to be reachable. For example, if you have `/foo` and `/foo/bar`, you must place the url `/foo/bar` before `/foo` or else the mapping for `/foo/bar` will never be reached.

---

Section: Local Development > Run Your Application Locally > URL Mapping (part 3/3)
URL: https://discord.com/developers/docs/activities/development-guides/local-development
| ✅ DO                                                        | ❌ DON'T                                                         |
|--------------------------------------------------------------|------------------------------------------------------------------|
| Requests mapped correctly                                    | Requests to /foo/bar will incorrectly be sent to `foo.com`       |
| [Image: url-mapping-do.png] | [Image: url-mapping-dont.png] |

#### Exceptions

The aforementioned "sandbox" is enforced by a [Content Security Policy (CSP)](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP). We have some notable exceptions to our CSP, meaning application clients may make requests to these URLs without hitting the proxy and therefore without establishing mappings. Notable exceptions include:

- `https://discord.com/api/`
- `https://canary.discord.com/api/`
- `https://ptb.discord.com/api/`
- `https://cdn.discordapp.com/attachments/`
- `https://cdn.discordapp.com/avatars/`
- `https://cdn.discordapp.com/icons/`
- `https://media.discordapp.net/attachments/`
- `https://media.discordapp.net/avatars/`
- `https://media.discordapp.net/icons/`

---

---

Related screenshots:
IMAGE: images/activities/url-mapping-tutorial.png | Configuring your URL Mapping | Building Your First Activity in Discord > Set up your Activity URL Mapping
IMAGE: images/activities/url-mapping-do.png | url-mapping-do.png | Local Development > URL Mapping
==================================[1m Ai Message [0m==================================

To set up a URL mapping for your Activity in the Developer Portal, follow these steps:

1. Go to your app's settings in the Developer Portal.
2. Click on the **URL Mappings** page under **Activities** on the left-hand sidebar.
3. Enter the URL you generated from `cloudflared` or your network tunnel address in the **TARGET** field for the **PREFIX** `/`.

For example:

| PREFIX | TARGET                                  |
|--------|-----------------------------------------|
| `/`    | `funky-jogging-bunny.trycloudflare.com` |

You can also create additional mappings for other prefixes and targets as needed. For example, if you want to request `https://some-api.com`, you can create a mapping with the **PREFIX** set to `/api` and the **TARGET** set to `some-api.com`.

For more details, refer to the [Discord Developer Docs](https://discord.com/developers/docs/activities/building-an-activity).

Screenshots:
- [Configuring your URL Mapping](images/activities/url-mapping-tutorial.png)
- [url-mapping-do.png](images/activities/url-mapping-do.png)
```

## B3. Bonus 3: live Discord status

```text
================================[1m Human Message [0m=================================

Is Discord having any problems right now?
==================================[1m Ai Message [0m==================================
Tool Calls:
  check_discord_status (120bc475-462c-4f13-baf7-d832482b7bb1)
 Call ID: 120bc475-462c-4f13-baf7-d832482b7bb1
  Args:
=================================[1m Tool Message [0m=================================
Name: check_discord_status

Overall: All Systems Operational (updated 2026-12-10T12:39:45.821-08:00)
All components are operational.
==================================[1m Ai Message [0m==================================

Discord is currently operational with no reported issues. All systems are functioning normally.
```
