import asyncio
import logging
from dataclasses import dataclass

from dotenv import load_dotenv

# Captures the screenshot from your local computer
# Controls your local keyboard and mouse based on the model predicted actions
from oagi import AsyncPyautoguiActionHandler, AsyncScreenshotMaker, TaskerAgent
from oagi.agent.tasker import Planner
from oagi.constants import (
    DEFAULT_MAX_STEPS,
    DEFAULT_REFLECTION_INTERVAL,
    DEFAULT_STEP_DELAY,
    DEFAULT_TEMPERATURE,
)
from oagi.types import (
    Action,
    ActionEvent,
    AsyncImageProvider,
    ObserverEvent,
    PlanEvent,
    SplitEvent,
)
from oagi.types.step_observer import AsyncObserver

from utility import (
    extract_end_of_todo_index,
    extract_start_of_todo_index,
    find_first_key_for_value,
)

load_dotenv()


def custom_log(msg: str):
    print(f"[branching_ex1] {msg}")


type NodeId = str


@dataclass
class Edge:
    condition: str
    target: NodeId


@dataclass
class Flowchart:
    nodes: dict[NodeId, str]
    outEdges: dict[NodeId, list[Edge]]


class MyAsyncObserver(AsyncObserver):
    agent: TaskerAgent
    actions: list[Action]
    flowchart: Flowchart
    image_provider: AsyncImageProvider

    def __init__(self, flowchart: Flowchart, image_provider: AsyncImageProvider):
        self.flowchart = flowchart
        self.image_provider = image_provider
        self.actions = []

    async def on_event(self, event: ObserverEvent) -> None:
        custom_log(f"MyAsyncObserver.on_event({str(event)})")

        if isinstance(event, ActionEvent):
            self.actions += event.actions
        elif isinstance(event, PlanEvent):
            pass
        elif isinstance(event, SplitEvent):
            start_todo_index = extract_start_of_todo_index(event.label)
            if start_todo_index is not None:
                pass
            else:
                end_todo_index = extract_end_of_todo_index(event.label)
                if end_todo_index is not None:
                    # TODO: decide between different next todos
                    todo = self.agent.memory.todos[end_todo_index]
                    source_node_id = find_first_key_for_value(
                        todo.description, self.flowchart.nodes
                    )
                    if source_node_id is None:
                        raise ValueError(
                            f"Could not find node for todo with description: {todo.description}"
                        )
                    edges = self.flowchart.outEdges[source_node_id]
                    edge_index = await decide_between_conditions(
                        self, [edge.condition for edge in edges]
                    )
                    if edge_index is None:
                        # Since by default we just don't add a new todo, the execution will just stop here.
                        pass
                    else:
                        edge = edges[edge_index]
                        target_node = self.flowchart.nodes[edge.target]
                        custom_log(f"decided on this todo node: {target_node}")
                        self.agent.append_todo(target_node)

        return


# this is based on _reflect_and_decide
async def decide_between_conditions(
    step_observer: MyAsyncObserver,
    conditions: list[str],
) -> int | None:
    """Reflect on progress and decide which condition is satisfied.

    Args:
        image_provider: Provider for capturing screenshots
        conditions: List of possible conditions to check.

    Returns:
        Index of the condition decided to be satisfied, or None if none of the conditions were considered satisfied.
    """
    logger = logging.getLogger(__name__)
    logger.info("Reflecting on progress in order to decide next step")

    planner = Planner()
    context = dict()

    screenshot = await step_observer.image_provider()
    recent_actions = step_observer.actions[
        -step_observer.agent.reflection_interval :
    ]

    for i, condition in enumerate(conditions):
        reflection, request_id = await planner.reflect(
            [],
            context,
            screenshot,
            memory=None,
            todo_index=None,
            current_instruction=condition,
            reflection_interval=step_observer.agent.reflection_interval,
        )
        if reflection.success_assessment:
            return i

    return None


async def main():
    overall_task_description = "Search for a particular image online."
    start_todo_description = "Go to https://google.com"
    flowchart = Flowchart(
        nodes={
            "start": start_todo_description,
            "logged-in": 'Use Google to search for "cute dog"',
            "logged-out": 'Use Google to search for "cute cat"',
        },
        outEdges={
            "start": [
                Edge("The user is logged in to their Google account.", "logged-in"),
                Edge(
                    "The user is NOT logged in to their Google account.", "logged-out"
                ),
            ],
        },
    )

    image_provider = AsyncScreenshotMaker()
    step_observer = MyAsyncObserver(flowchart, image_provider)
    agent = TaskerAgent(
        api_key=None,
        base_url=None,
        model="lux-actor-1",
        max_steps=DEFAULT_MAX_STEPS,
        temperature=DEFAULT_TEMPERATURE,
        step_delay=DEFAULT_STEP_DELAY,
        reflection_interval=DEFAULT_REFLECTION_INTERVAL,
        planner=None,
        step_observer=step_observer,  # pyright: ignore[reportArgumentType]
    )
    step_observer.agent = agent

    agent.set_task(
        task=overall_task_description,
        todos=[
            start_todo_description,
        ],
    )

    await agent.execute(
        instruction=overall_task_description,
        action_handler=AsyncPyautoguiActionHandler(),
        image_provider=image_provider,
    )


asyncio.run(main())
