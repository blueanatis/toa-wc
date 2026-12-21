# Thread Word Counter

Website for counting all words written by user in an RP thread, given a Tumblr username & tag. Deployed at [toa-wc.vercel.app](https://toa-wc.vercel.app/).

## Inputs

- **Username** - Blog username. Do not include 'tumblr.com' or any other tags: username alone will suffice.
- **Thread Tag** - Thread tag / tag to be searched.
- **Filters**:
    - **Thread uses legacy formatting** - Check if counting words for a thread NOT in NPF format (pre-2023).
    - **Thread has unnecessary indented text** - Check if thread contains indented text that should not be counted (e.g. combat logs, dice rolls).
    - **Thread starts with an ask & photo divider** - Check if first post of thread contains a copied / pasted ask & answer that is separated by a photo divider. Common for Ethereal Ball & other ask-based events.
    - **Thread starts with an ask** - Check if start of thread is an ask post (externally linked or otherwise).

## Questions

Message me! :D