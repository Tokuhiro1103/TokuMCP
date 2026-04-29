from mcp.server.fastmcp import FastMCP  

from src.prompts.evaluate import register_prompts_evaluate_fit
from src.prompts.interview import register_prompts_interview
from src.prompts.summarize import register_prompts_summarize
from src.resources.profile import register_resources_profile
from src.resources.projects import register_resources_projects
from src.resources.resume import register_resources_resume
from src.tools.projects import register_tools_projects
from src.tools.search import register_tools_search
from src.tools.skill_match import register_tools_skill_match
from src.tools.skills import register_tools_skills
from src.tools.work_history import register_tools_work_history

mcp = FastMCP("toku-portfolio")

register_tools_search(mcp)
register_tools_projects(mcp)
register_tools_skills(mcp)
register_tools_work_history(mcp)
register_tools_skill_match(mcp)

register_resources_profile(mcp)
register_resources_resume(mcp)
register_resources_projects(mcp)

register_prompts_interview(mcp)
register_prompts_evaluate_fit(mcp)
register_prompts_summarize(mcp)

if __name__ == "__main__":
    mcp.run(transport="stdio")
