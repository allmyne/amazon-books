# Mandatory workspace security policy

The authorized workspace is the local folder explicitly selected for the Amazon books project, including its subdirectories.



The following restrictions apply to all agents, tasks, skills, scripts and subprocesses:

- Never read, search, list, create, modify or delete user files outside the authorized workspace.
- Never follow symbolic links that lead outside the workspace.
- Never request expanded filesystem permissions.
- Never access personal documents, credentials, environment secrets or unrelated repositories.
- Never install software without explicit user approval.
- Never push changes to GitHub without explicit user approval.
- Never attempt to bypass these restrictions.
- If a task cannot be completed within these boundaries, stop and explain the limitation.
- Apply these restrictions to all delegated agents.

Normal execution of installed tools is permitted, provided it respects these restrictions on user data.



These rules remain applicable regardless of the task being performed or the laptop being used.
