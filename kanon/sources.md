---
type: sources
status: reference
updated: 2026-12-07
---

# Owner Sources

> **Summary:** The owner's requests and answers, recorded verbatim. Decisions in
> `kanon/decisions/` are derived from these; agents work from the decisions, not from this file.

## 1. Original Brief (2026-11-13)
> this is a new repo to create a project similar to a proposed idea for an autonomous AI creation machine, first dubbed "agora". this is to supercede it, hence the Latin name "Mercatus". The overarching idea is to create an engine that allows users to keep a layer of context across an entire project, so that different specialist roles can contribute to a shared repo with context and documentation about features, builds, fixes, ideas, etc and a "marketplace" of specialised agents will use that context to build out the desired product.
> This engine needs to exist initially as a blank slate. a module that can be easily imported into any repo and begin working immediately through whatever AI model is connected to it. it should expand alongside the user's requirements and alongside the project itself to be everything they need it to be, and to help create whatever it is they lay out their requirements for.
> As a basis, three agent harnesses were created by Github user Antikas called "Pinax", "Autobuild" and "Ergasterion". These would exist as part of the marketplace and be called upon by the engine as it required them. I want to expand this idea so that the engine has access to a wide variety of agents, each specialised to a specific skill within an ecosystem and these models are added in as they are required, as if onboarding a new expert in a team.
> This engine should follow the Koine loop, as defined in Antikas' "koine-os" project in which an independent subagent reviewer reviews all agent output to refine it before passing back to a human user for explicit approval. Documentation should be heart of this context engine, keeping human-facing and readable documentation alongside everything created so that the specialist teams using this are always in the loop and up-to-date about whats happening in it.
> Research the projects I've given you and report back to me with a detailed plan on how this idea is achievable. Ask questions as required, do your own research, make sure all decisions have backing and don't infer information that doesn't have extensive support.

## 2. Answers to Plan Questions (2026-11-13)

> 1. agora was an idea, not a repo. i can't provide more information on it, its just background.
> 2. everything should be in scope. this engine should work to take and refine the users requirements into actionable steps, create work tickets to carry them out, call on the required tools (such as ergasterion) to turn those work tickets into actual code. one might create a poc, one might oversee security, one could create code automations, etc.
> 3. the engine should pull these in as needed. it would need an actual central marketplace to hold the agents and an easy way for new ones to be submitted and for existing engines to pull them in as required.
> 4. there should be human approval on major gates, where plans/decisions/documentation/etc are given to the user clearly and they approve or request changes where they see fit.
> 5. for now, claude code. but this should work theoretically with whatever assistant accesses the project.
> 6. these are suitable
> 7. not yet, I want to prove it in myself first and come to a project once the core is functional

## 3. Naming (2026-11-13 to 2026-11-15)

> mercatus is the latin name for a marketplace already. my naming convention need-be reevaluated. i want to stick with koine's greek naming convention. if the marketplace is a collection of agents and tools named after mythology, it should have a suitable name for it. then the engine itself need have a better name too.

Chosen in a question: marketplace **Pantheon**. Engine name requirements, as given across
the following answers:

> whilst being true to the naming convention, this also need have a memorable and easily-spellable name so that people are able to use it. reevaluate.

> I've changed my mind. Athena is a far more fitting name for this engine, as it manages the wisdom and strategy of the team using it. check whether this would be an issue

> I want something shorter than Parthenon, preferably 6 letters max, and easy to spell and pronounce phonetically, that's close enough in the projects meaning to the character's purpose

> suggest further options, exploring more into the project itself's purpose rather than just athenas role. perhaps explore into options similar to koine in being a common ancient greek word rather than a mythological character

Chosen in a question: engine **Kanon**.

## 4. GitHub and Cost (2026-11-13)

> to make the engine clearer in how it works and have some mechanical grounding to lean on, i would like to give it a start via using github. this should be an optional addition to make it work better for users or larger groups. I want it to make full use of github projects for tracking the work tickets created and where tools are in their production, tie this to branches which can be merged together into reviewable PRs that have a breakdown in the description, and the reviewer notes underneath. this can better keep track of work and history in a human-readable way as well as within the repo itself for the agents. this should keep in mind action minutes for small groups, and not use them unnecessarily. the entire loop should be token-conscious as well and not burn through money for very little output.

## 5. Start of Phase 0 (2026-11-13)

> begin phase 0.

## 6. Agent Conduct and Writing (2026-11-14)

> as part of the engine, agents should be required to ask questions regularly when needing extra information, rather than building out the whole gate and asking them at the end, they should push back against bad ideas and not be "yes-men" to everything, they should be realistic in expectations and act like a peer giving helpful feedback, including criticism. the agents should also speak in a human-like way and avoid verbose or unnecessary language, remaining professional but friendly within acceptable bounds. in any documentation or writing, AI-isms should be avoided at all costs and they should be written naturally and clearly, varying sentence structure and avoiding the repetitive nature of AI writing. questions and instructions should always be clear. Agents should also adapt themselves to the user's capability, using clear technical language if the user is able to, or avoiding overly-technical terms if they are less technically capable. they should gear themselves to provide help and guidance on the level of the user without being patronising, and avoid confusion. improve your own instructions with these parameters and add them as part of the basis of the engine.

## 7. Simplification (2026-11-16)

> there needs to be an easier way for users to interact using this engine, rather than summarising everything in this chat and wading through several lengthy documents, plans and gates. the koine way of doing all of it - including file structure, methods and documentation - will quickly become slow and cumbersome in larger projects and is already making it difficult to navigate and answer questions. there needs to be clearer identification to folders and to what needs reviewing. the amount of files produced can be optimised and the information in the files is far too wordy and overly complicated. Produced files should also have a more professional tone, they read too informal currently. They should be laid out clearly and satisfyingly, with obvious headers and summaries

Chosen in questions: a single `kanon/` folder; one file per piece of work; daily log, per-folder
indexes, tags and aliases dropped; sources kept; Phase 0 restructured before approval.

## 8. Approvals (2026-11-16)

> R-1:
> All 9 decisions approved
> R-2:
> Approved.

## 9. Phase Order (2026-11-17)

> phases 2 and 3 seem out of order. the branches and pull requests should be a basis created earlier, preferably rolled into this current phase 1 building. the github project board wouldn't be viable until after the branches and prs were sorted anyway

Chosen in questions: Kanon's GitHub identity is a GitHub App; the revised order is approved; the
Phase 1 work file's plan-first exception is accepted.

## 10. Agent Files and Profiles (2026-11-17)

> yes do add it. any necessary information for the claude file to run the engine should be imported into it. identify and split out the agent instructions into specific ones for me and the behavioural standard for Kanon itself

> this will need to be sorted for when the project goes ahead too, as each individual user in a repo that's using Kanon will need their own profile. these would all risk overlapping/overwriting when teams push to remote. all agent files will need to be added to gitignore, even when this project is imported in live environments. figure out a way this can be optimised and best done for when this exists in real environments and how that can apply here too.

> R-1 approve

## 11. Owner Actions (2026-11-18)

> give me everything that needs doing on my side, and make sure that its reflected easily and kept up to date in the project in some way to make it easier to do

## 12. Desk and Atlas (2026-11-18)

> owner setup doesn't need to be kept in the repo, instructions for the creation of things relating directly to the setup of this repo can be kept as current actions within the REVIEW file (which could be better named now that it includes actions). for all general repos, REVIEW.md and STATUS.md shouldn't be committed right? maybe status can, but REVIEW again pertains to the current local user's actions and decisions so these may be useful on the current branch if people switch between them but in the core project, where multiple features are being done at once, these will end up overlapping. consider this and identify a fix.

> could Atlas be an agent archetype extension to koine's existing ones that manages the review and actions required by the user, managing the DESK.md file that gives these steps in an ordered, structured, and easily interactable file? it may require the DESK being expanded out into something more than an md file so that reviews can be more interactive, and actions can be more visually helpful

Chosen in questions: roadmap committed, status generated; the Desk as a self-contained page with no server.

> R-1 approved. actions all complete

The owner also reported the A-5 test session: the setup script is safe and valid, but that session had no Kanon checkout, so the real install was not proven; `uv` may not be on the PATH before the script adds `~/.local/bin`.

## 13. Commit Signing (2026-11-18)

> identify the cause of the commit signing error and ensure it doesn't happen again

Chosen in a question before this: commit unsigned until the signing helper returns.

## 14. Desk Layout (2026-11-18)

> the copy button doesn't work in the desk.html file. its also not very clearly laid out or easy to skim and read. make it generate more interactively (headers as clear tabs, proper buttons, items split into cards that can be expanded for more info

> approve destructive-command-guard

## 15. Review and Action Records (2026-11-19)

> is there a way that the desk can become more integrated with either vscode, claude code or another application as an actual interactive reviewing method, and action step record that you can access without it taking too many excess tokens to recreate every time? it would preferably allow you to see steps ticked with any necessary notes users give about them, and allow users to add review notes to specific files or even directly to any line(s). I'm aiming to make it as easy as possible for any user to explore and use but it also shouldn't take too much away from time or cost of the project that Kanon is doing.

> I like A, I think it would be a good starting point, but it does tie Kanon heavily to github. this may also run into problems on github enterprise where users may not have very elevated permissions with use of Kanon, or the enterprise limits use of projects  or other github features altogether

> does a new agent role need to be added for repository interaction management and tracking or will that be done via communication between Atlas and the scribe one?

Chosen in questions: option A with capability tiers and a Git-only floor; no new role. Plan as P1-11: "yes".

> the github integration review work can be done in the same phase as the github projects integration work, as it won't be necessary until then anyway

## 16. Role Packaging and Roster (2026-11-19)

> can the existing roles be split into their own agents, as expansions that are added via the pantheon as required later? and can the roster of roles be expanded into other possibilities to improve the variety in what Kanon can facilitate?

> this seems okay as is and will be looked into closer to phase 4

## 17. Approvals (2026-11-19)

> approve agent-files-and-profiles
> approve desk-and-atlas
> approve destructive-command-guard

## 18. Pull Request Lifecycle (2026-11-23)

> as part of fixing the test suites, add capability to run CI checks on the PR creation so that this can be checked

> to avoid using too many action minutes, all kanon reviewers and updates should be done before pushing to PR, to avoid triggering a run on work that fails review and needs changing anyway. the PR should be done on a COMPLETED piece of work, as the final step after all reviews, changes and edits are done. PRs should be opened as drafts, initially and then marked as open once the entire work is complete and its ready to be merged back into main itself - at which point the actions should run. when a human user submits a full review via github or when the CI tests fail, then the PR should be marked as draft again until such a point its ready for an actual review where it should be reopened and cause the CI to run again.

Chosen in questions: changes-requested and comment reviews return a pull request to draft; approvals
and bot reviews do not. A small Actions job, not the assistant, returns it to draft.

## 19. Branch Update and Local Configuration (2026-11-23)

> when finished: update branch from main and fix your local configuration

## 20. Remote Session Limits (2026-11-23)

> branch has been merged. that local setup is continuing to work on further local fixes. in the meantime, can you investigate the reasons behind not being able to properly complete tasks in remote sessions and find fixes yourself to manage this problem or suggest to me fixes and ways in which those problems can be circumvented.

## 21. Direction After Phase 1 (2026-12-07)

> Above all, Kanon is the engine that defines the way the agents work together. It should be deterministic and reliable and maintain rules and enforcements via guardrails defined in hard code and instruction.

> It will need to be able to work in a wide variety of different types of projects. It should work alongside single-user projects, small teams of generalised specialists that may vary in technical competence, and even massive organisations containing different projects entirely - each with completely different teams and technical specialists or non-technical specialists or those who aren't specialists at all.

> It should also be designed to function using different available models, different methods of models, in repos that may already make use of agents, projects that are just beginning and projects that have existed for however much time already, using different harnesses or IDEs or applications.

> It should be easy and straightforward for setup, use, and seeing the immediate benefit, as well as make it easier for new onboarders to get stuck into a project as quick and painlessly as possible, and keep existing team members up to date on what's happening.

> The intricate workings of the engine itself should be kept minimal as possible in the project's footprint, so as not to overlap anything the project already contains or may need to contain. It can keep documentation separately so long as that documentation is clear, labelled, easy to find/navigate and human readable. As much as possible, it should categorise everything robustly and sensibly, but without overcomplicating use or inflating file sizes with unnecessary information or even creating unnecessary files entirely.

> Kanon will have multiple integrations - which can be imported the same way as tools and agents from the pantheon - that can directly interface it with certain frameworks, applications, models, hosting services, deployments, team structures, etc etc etc. These can be identified and contributed in the same way.

> The core engine structure should follow existing SDLC lifecycles to manage the overall project structure, and could pull these from the pantheon as well, being identified in the same way that agent necessity is.

> Kanon should be focused at being an AI-driven co-worker. It is not a build-all tool and it is not a team member in its own right. It exists to guide existing members toward a shared goal (or a single user to a manageable outcome), it does not complete all work for them and does not make its own decisions, but will work alongside them to enable everything they want to be capable of doing. It should complete the grunt work and speed their delivery, and provide all necessary information at a level that the user is comfortable with to enable them to learn throughout the process and ensure that they're making the best informed decisions they can throughout. All information should be given in a concise, clear way and be easily ingestible; taking care not to bombard them with walls of text or overcomplicated terms or verbose outputs, and explain things in a relevant way to their case.

> The following requirements will be a backbone to how Kanon functions and is interacted with, so a basic version of them will need to be built out but in a fashion that it can be easily switched out with alternate versions from the pantheon when these eventually exist. Setup will likely identify the necessary variants to begin with, but for now basic ones will be the defaults:

> A lifecycle; the structure the engine follows to reach the outcome that the user wants. The best beginning default state is similar to an Agile way of working. A planning stage in which the user gives all necessary sourcing, requirements, intentions, desires, and anything else of relevance; these should be refined using an appropriate agent that can poke holes in their reasonings, glean all necessary details, identify missing information, and break down ideas into their components parts to inspect their overall goal. An analysis section where the necessary agents and tools (or further setup for integrations and structures if its a fresh project or it'll be necessary to make these changes/expansions to continue) can be identified and proposed, all relevant context can be gathered around the problem/feature/improvement - aimed at reducing duplication of work for issues that are already completed, identifying simple solutions or further refactorings of the project or requirements to suit a better route, or otherwise related stuff - so that users can decide an informed path forward and ensure they are educated on what they are doing, and for the engine to begin working on the plan. A design stage where the plan comes together in full effect; the user and agents work hand-in-hand to build out how the outcome will look and the best way they agree together in order to get there, both being able to easily give informed feedback on decisions, and answer questions around uncertainties on both sides, and decide on the work that will be needed to get there. An implementation stage, where the work begins and the user can work alongside agents to complete the work necessary to fulfil the plan, this may just be guiding work for grunt creation of parts but should always feed back and forth with the user to ensure changes are understood and aligned, and should also easily enable users who want to do some of the work themselves, providing granular context and information finding where they may need it to complete certain parts. A testing stage; this may be rolled in where necessary as part of the implementation (such as with TDD) but it should ensure that the testing of the project itself is robust, creation of any internal unit tests are accurate, and general coverage is acceptable - the user should be aware of tests and happy that they cover everything necessary. Findings here may feed back into development and begin that phase, or this may then pass onto the next item of work also back in the development phase. For designs that require multiple work items this can happen multiple times, and then have a "design testing" section that fully ensures testing for a full feature with system and integration tests, and manual test steps. As with implementation, this should mostly automate grunt work and ensure users are making informed decisions. Finally, deployment and maintenance. This should help users deploy/prepare/release anything they've created in a safe and secure way that can reach their intended audience (most requirements for this should've been captured in planning and analysis), and then upkeep the health of that project in whatever way it may require. This can be a more freeform option up to the agent helping to complete this. The entire lifecycle structure should be modular, allowing for later expansion toward different lifecycle models which can change/switch/reorder stages as teams see fit. On the pantheon this could be imported via a selection of stages (which can be contributed toward for new ones), and then a structure either defined by the team, recommended and refined on by the analysis stage for a project, or chosen from several preset options. Lifecycles should be strict enough in their structure but widely applicable in their use cases, and for different granularities. For some examples: a single user making a small project may want a simple agile structure to follow to build out an app they already have in mind, and deploy new versions as they're made. a single user making a larger project may want an overarching Waterfall structure with the implementation stage employing an agile workflow within it, iterating on changes and improvements until they're happy with the final product and either deploying per agile cycle completion or all at once within an applicable later stage in the waterfall structure. a small team may want a structure that allows them to collaborate on an overarching project delivery using business-agile where each implementation stage includes an app-version-focused software-agile structure which, within its implementation, contains a waterfall lifecycle that each of them individually follow to complete their assigned feature work. a large organisation may have an org-initiative lifecycle where every phase contains child phases per business unit and each of those contains a child lifecycle for specific teams, wherein necessary contexts may have to travel across multiple child/parent (or cousin(?)) relationships to make it to the team that needs it during their own analysis stages.

> A version control structure. For now, Git will be a direct requirement for projects using Kanon. The lifecycle structure that the engine is following for a project should be mirrored in how it manages its version control, and necessary documents and artefacts should be clearly defined by the stage they're created by and easily referenceable from the stages that need them. Version control methods will need to be reconsidered later for MUCH larger projects and multi-team multi-project multi-initiative orgs but for now, the branch naming structure and work-following methods of the engine should be easily identifiable toward the structure being followed. Presuming the repo contains only one project, I propose that it should be a core work branch with an identifier to the work itself, which is based on main. Branching from this should be individual branches related to stages through that work named in the format `<stage>/<part (if applicable)>/<version (if applicable)>/<work identifier>`. These, on completion, can be merged back into the core work branch, wherein work that's dependent on a previous stage or process can then branch off of this new work branch version. Branches should only contain similar work and closely related changes, without creating excess new branches for things that can be grouped together. This branch structure should also be modular and somewhat-configurable, so that it works in the way users want, but it should always be done in a sensible and clear manner. Each branch should have a reviewer run (up to 2 rounds) before opening the PR which allows for the user (or only applicable users to that work type in a wider team environment) a chance to review it manually for that work to continue back into the core work branch, and this should be done at intervals that are small enough in work to allow for easy reviews and understanding but not so regularly that work becomes overly reliant on a review to continue or cause an overwhelming amount of reviews to pile up. example for a small project: user wants to create a new page for a frontend app that displays usage metrics already given by a backend service. new core work branch `metrics-page` is created from the requirements given in the planning stage and then branch `planning/metrics-page` is branched off which contains the design for the page, and plan for necessary work created in the analysis and design stages as well as any other relevant artefacts. the user re-reviews the created plan using the PR in GitHub and approves it. it merges back into `metrics-page`. implementation can now begin on the 3 work items identified in the plan and design - build out the one UI component that the page will need that doesn't exist yet, create a call to the appropriate POC service's endpoint to get the necessary metrics, and create and fill out the page with the (now all existing) UI components & wire up the endpoint call. The first one is begun on a new branch `implementation/info-card-component/metrics-page`, and completed. An independent review agent checks the changes and approves, so its pushed to a PR, the user reviews it on GitHub again and likes the changes so approves and it merges. The second one is begun on a new branch from the newer version of the core work branch `implementation/usage-call/metrics-page` and completes the same way, same with the 3rd item. With `metrics-page` complete in work, a reviewer tests and reviews the entire work branch - up to 3 review rounds on this larger one - and finds some changes to be made. These are taken back to the analysis and design phase and `planning/v2/metrics-page` is born of those findings (if they're big enough). its reviewed by an agent, and passes, and then the user and merges/This needs one more work item to be done so `implementation/fix-<something>/metrics-page` or even `implementation/usage-call/v2/metrics/page` is made and used to complete the work, and same again for reviewing. The core branch is reviewed again on all work completion and given the green light, so a full `main <- metrics-page` PR is made and the user can review the tests, review findings, changes in full before approving and merging if they wish. this should scale too with large groups where different human reviewers than the user creating these changes with kanon should be required instead, and where work may be completed by different or the same person in parallel if possible, and handing to dependent work later (i.e the UI and endpoint call work can be done by different people in parallel and then easily handed to whoever creates the page in full) and there should be clear ways to represent, communicate and manage that kind of work.

> Accurate status tracking. The Desk works well for now for seeing active decisions and actions required per person, but where an action may need to be done by a user other than the one making local changes on a branch, there's no way of moving it across. It also doesn't provide an easy way to see the full status of work across multiple branches or projects as a whole or giving up-to-date missing requirements/dependencies and roadmaps for further development laying out clear paths to follow. Some kind of visual representation will need to be created for full lifecycle structures, so that teams can easily see work that's planned and required across their lifecycle and what needs to be done in certain orders, requires actions to be done by different people, and what decisions are outlying and what work is dependent on any of these to begin/continue. As well as just a clear record of what's been completed so far. This should be interactable and give easy access to applicable work, artefacts or other documents that support or explain nodes. The initial method for this should preferably be as low-overhead as possible and be able to apply across as many different harnesses, teams, way of working, agents, environments as possible but where necessary further integrations for specific apps or frameworks are needed, it should be open for these to be imported from the pantheon or available as plugins/extensions for harnesses or applications.

> Multiple integrations for git services, project organisation apps, etc. Some kind of hosting service for any session (running on any kind of remote or local environment) to securely, safely and easily connect and manage the applicable repositories via a centralised provided App, whether it be on GitHub, GitLab, or otherwise. Fallbacks should be easily available at default that allow for these to be done in stricter environments, using default tools or CLI. Also include for project-board type things like interfacing with Jira or GitHub projects for teams with existing tools, so Kanon can easily import context from existing tickets, or even manage and create new tickets based on lifecycle stages or required actions/work.

> Complete refactoring. Ensure all parts of the engine follow proper industry standard code standards including but not limited to single-sourcing of truth, reduction in duplication, abstraction, simplicity and reusability. This should apply to what's already built in kanon and further rules toward building it as well as rules toward anything built using it. As part of project setup, perhaps scan for existing linting, formatting and other code analysis tools and suggest including any that are missing and give reasoning toward improvements in existing projects as part of this, or why certain tools may benefit given the context, size, complexity and use case of new/existing projects.

> Overall, Kanon should be built with modularity in mind. It is an engine that directs organisation, refinement, and creation alongside users. It begins small and builds outwards alongside the project and contributors, never overstating or overexerting itself, and being a tool for creation rather than a fully encompassing method of it. Every part should be standardised, clean, quick, and abstracted, taking only what it needs and performing only what it was designed to do. Its a complex ecosystem of highly-refined specialist parts. As standard across Kanon wherever its used: Agents should only act in their own capability, handing off where necessary, they should be realistic and inquisitive, they should always push back on bad ideas and work to refine them into useable ones, they should not be allowed to be yes-men and should give honest feedback on anything given by users. They should also be thorough and consider things through before beginning work and be token-conscious. All details should be confirmed with users and nothing should be inferred from incomplete evidence. Users should be empowered to work toward a goal without being railroaded or taken over completely, they should be guided toward their goal and assisted in improving or refining that goal at any point in the journey, without simply being carried there.

## 22. Completion Records (2026-12-07)

> as part of refinement, the accurate status work will have to provide an easy and interactable way to mark work as done/resolved/merged/approved. work can't be completed and then require another random merge to mark it as such. fit into the roadmap before 1.0 at a suitable place where this can be investigated and a better method can be identified for records.

## 23. Phase 2 Standards and Ecosystems (2026-12-16)

> Start with those options, but make them easily configurable and swappable with whatever the live environment may be using or whatever it's own users may be using. those standards are fine for the development of forge itself. keep in mind that forge will need to aim toward availability for other language's package managers too - such as adding to npm for node js/ts projects or the applicable ones for java development, etc. this should be approached in an easily applicable way, so that parts, components and capability is as reusable across all as easily as possible and there's a focus on reduction of duplication.

Chosen in questions: "forge" was a typo for Kanon; an npm package is in release 1.0 ("npm in 1.0 too"); the `guard-bypass-fixes` branch is dropped ("Drop it").

## 24. Existing Codes (2026-12-16)

> codes remain as-are until the actual work to change them is in and they change from that point, leaving all existing ones as the old format, with tech debt recorded that a migration should be done of the old codes as a backlog item to be slotted into a phase where appropriate and/or necessary.
