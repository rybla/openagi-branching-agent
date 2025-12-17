import asyncio

from dotenv import load_dotenv

# Captures the screenshot from your local computer
# Controls your local keyboard and mouse based on the model predicted actions
from oagi import AsyncPyautoguiActionHandler, AsyncScreenshotMaker, TaskerAgent
from oagi.constants import (
    DEFAULT_MAX_STEPS,
    DEFAULT_REFLECTION_INTERVAL,
    DEFAULT_STEP_DELAY,
    DEFAULT_TEMPERATURE,
)
from oagi.types import ObserverEvent
from oagi.types.step_observer import AsyncObserver

load_dotenv()


class MyAsyncObserver(AsyncObserver):
    async def on_event(self, event: ObserverEvent) -> None:
        print(str(event))
        return


async def main():
    agent = TaskerAgent(
        api_key=None,
        base_url=None,
        model="lux-actor-1",
        max_steps=DEFAULT_MAX_STEPS,
        temperature=DEFAULT_TEMPERATURE,
        step_delay=DEFAULT_STEP_DELAY,
        reflection_interval=DEFAULT_REFLECTION_INTERVAL,
        planner=None,
        step_observer=MyAsyncObserver(),  # pyright: ignore[reportArgumentType]
    )

    agent.set_task(
        task="Download an image of a cute dog.",
        todos=[
            "Go to https://google.com",
            'Search for "cute dog"',
            'Click on the "Images" tab',
            "Right-click on one of the images where the dog is looking at the camera",
            'Click the menu item labeled Save Image to "Downloads"',
        ],
    )

    await agent.execute(
        instruction="Download an image of a cute dog.",
        action_handler=AsyncPyautoguiActionHandler(),
        image_provider=AsyncScreenshotMaker(),
    )


asyncio.run(main())
