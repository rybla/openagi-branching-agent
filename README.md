# openagi-branching-agent

I built this project during the [Computer Use: Hack Night at Git](https://hackersquad.io/builders/dashboard/events/cm5vmcvvf000cov0lrdb89ci8).

This project implements a simple way to build branching computer-use agents for [OpenAGI's computer-use framework](https://developer.agiopen.org/docs/index), which are defined by [finite state machines](https://en.wikipedia.org/wiki/Finite-state_machine) where the nodes are labeled by task descriptions and the edges are labeled by conditions to be evaluated of a screenshot.

[OpenAGI's computer-use framework](https://developer.agiopen.org/docs/index) already implements a functionality where a model checks if the current task has been done by taking into account recent actions and a current screenshot. I re-use this functionality to check if any of the conditions associated with the edges that have the current node as a source are satisfied of the current screenshot. If one of them is, then that edge's target node's associated task is added to the to-do list and focused on next by the agent.

A very simple example agent using this feature is demonstrated in `branching_ex1.py`. A recording of it's behavior can be viewed here.

[![Watch the demo](https://youtu.be/tydgM0MStAo/hqdefault.jpg)](https://youtu.be/tydgM0MStAo)
