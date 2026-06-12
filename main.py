import time

import requests
from ulauncher.api.client.Extension import Extension
from ulauncher.api.client.EventListener import EventListener
from ulauncher.api.shared.event import KeywordQueryEvent, ItemEnterEvent
from ulauncher.api.shared.item.ExtensionResultItem import ExtensionResultItem
from ulauncher.api.shared.action.RenderResultListAction import RenderResultListAction
from ulauncher.api.shared.action.HideWindowAction import HideWindowAction
from ulauncher.api.shared.action.DoNothingAction import DoNothingAction
from ulauncher.api.shared.action.ExtensionCustomAction import ExtensionCustomAction

TODOIST_TASKS_URL = "https://api.todoist.com/api/v1/tasks"


class TodoistExtension(Extension):
    def __init__(self):
        super().__init__()
        self.subscribe(KeywordQueryEvent, KeywordQueryEventListener())
        self.subscribe(ItemEnterEvent, ItemEnterEventListener())


class KeywordQueryEventListener(EventListener):
    def on_event(self, event, extension):
        api_token = extension.preferences.get("api_token", "")
        text = (event.get_argument() or "").strip()

        if not api_token:
            return RenderResultListAction([ExtensionResultItem(
                icon="images/icon.png",
                name="Todoist API token not set",
                description="Open this extension's preferences and add your API token",
                on_enter=DoNothingAction(),
            )])

        if not text:
            return RenderResultListAction([ExtensionResultItem(
                icon="images/icon.png",
                name="Type a task to add to Todoist",
                description='e.g. "tt buy milk"',
                on_enter=DoNothingAction(),
            )])

        return RenderResultListAction([ExtensionResultItem(
            icon="images/icon.png",
            name='Add task: "%s"' % text,
            description="Press Enter to add this to your Todoist Inbox",
            on_enter=ExtensionCustomAction(text, keep_app_open=True),
        )])


class ItemEnterEventListener(EventListener):
    def on_event(self, event, extension):
        text = event.get_data()
        api_token = extension.preferences.get("api_token", "")

        try:
            response = requests.post(
                TODOIST_TASKS_URL,
                json={"content": text},
                headers={
                    "Authorization": "Bearer %s" % api_token,
                    "Content-Type": "application/json",
                    "X-Request-Id": str(time.time()),
                },
                timeout=10,
            )
            if response.status_code == 200:
                return HideWindowAction()
            error = "Todoist returned %s" % response.status_code
        except requests.RequestException as e:
            error = str(e)

        return RenderResultListAction([ExtensionResultItem(
            icon="images/icon.png",
            name="Failed to add task",
            description=error,
            on_enter=DoNothingAction(),
        )])


if __name__ == "__main__":
    TodoistExtension().run()
