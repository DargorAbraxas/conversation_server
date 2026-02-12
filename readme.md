# Conversation Web server

This is the last version of the web server used for the experiment.


## To run the HTTP server (Locally)
Connect to the server forwarding a port, like:
```
ssh -L 8000:localhost:8000 <user>@<host> -i <path/to/key> 
```


In the server, run:

```
python manage.py runserver 0.0.0.0:8000
```

For long up times, it is recommended to run it using in a [screen](https://man7.org/linux/man-pages/man1/screen.1.html) session or in the background, as it might hang if logging into the console for too long.

## To run the HTTP server (expose over the internet)
Run the following:

```
sudo uvicorn web_voice.asgi:application \
    --host 0.0.0.0 \
    --port 443 \
    --ssl-certfile <path/to/fullchain.pem> \
    --ssl-keyfile <path/to/privkey.pem> \
    --workers 1 > server_log/test_log.log 2>&1 &
```
This will run the server in the background and forward the logs to `server_log/test_log.log`. Inside that file, you will see the PID. Turn the server down by killing the process.

Due to server constraints, make sure only one device is executing the conversation part at a time. Multiple users might get OOM issues.

The server is running over `uvicorn` as using nginx and other software would be an overkill for this small project.

It is need to run as `sudo` due to the `ssl` certifications. And `ssl` certificates are needed because of the webpage will ask for microphone permission and no browser allows this without `https`.

## Notes

- Use **Chromium-based** browsers. Other browsers might not work for issues related to media permissions and usage.
- It is recommended to use Incognito mode to prevent issues. The application uses session data, which is stored in the browser. Incognito mode clears these after closing the window.
- For security and consistency, you need to follow the process until **after** the demographics questions (i.e.`/participant` URL).
  - You can then just follow the `quotes/<question_id>` path to listen to the generated audio responses from the LLMs.
  - Go to `/conversation_explanation` and click the button to start the timed conversations.
  - The `CONVERSATION_DURATION` variable in the [settings file](web_voice/settings.py#155) controls how much timer, how much time the user talks with each bot.
- You must run the microservices first and **make sure they are listening already** before running this server. If you lauch this server while the services are not running, you will run into several issues.

### Changing the domain
If changing the domain name, make sure the new domain is added to the `ALLOWED_SETTINGS` variable in the [settings file](web_voice/settings.py#33)
For running over internet, using `https`, make sure to get new certificates and point correctly then in the startup script.

### Microservices
- The variables in the [settings file](web_voice/settings.py#144) control the URLs, including port numbers, for the microservices. Make sure they point to the correct directions in case of switching them.
- You can also find the `MODEL_OPTIONS`, which stores keys to be sent to the LLM microservice so it can loads the correct models for inference. If adding/changing models, make sure to make this keys match with the options in the service.

## Admin portal
Go to the `/admin` URL to see the responses. Create the superuser beforehand. All the views for visualizing the users and linked responses is already implemented.
You can see all the DB data here.

## Deleting the database
When the time comes to delete the data from users (Feb 2027), run
```
python manage.py shell
```
Then, to delete the users, run

```py
from questionnaire.models import User
User.objects.all().delete()
```

This will delete user data and the linked answers. It will keep the questions and answer options for them.
