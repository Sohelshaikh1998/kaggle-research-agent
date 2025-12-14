from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, END
from typing import TypedDict
from tools.kaggle_tools import KaggleTools
from tools.data_tools import DataCleaningTools
from langchain_ollama import ChatOllama


# Load environment variables
load_dotenv()

# Initialize tools
kaggle_tools = KaggleTools()
data_tools = DataCleaningTools()

# Initialize LLM
llm = ChatOllama(
    model="llama3.1:8b",
    temperature=0,
)


# ================================
# AGENT STATE
# ================================
class AgentState(TypedDict):
    user_query: str
    plan: str
    search_results: list
    selected_dataset: str
    download_result: dict
    csv_file_path: str
    load_result: dict
    analysis_result: dict
    clean_result: dict
    research_report: str
    export_result: dict
    messages: list


# ================================
# NODE 1: PLAN
# ================================
def plan_task(state: AgentState) -> AgentState:
    query = state["user_query"]

    prompt = f"""
    User wants: {query}

    Create a simple plan:
    1. Search dataset on Kaggle
    2. Download dataset
    3. Analyze data
    4. Clean data
    5. Generate research report
    6. Export results
    """

    response = llm.invoke(prompt)

    state["plan"] = response.content
    state["messages"] = [f"📋 Plan created"]

    return state


# ================================
# NODE 2: SEARCH
# ================================
def search_dataset(state: AgentState) -> AgentState:
    prompt = f""" 
            Extract ONLY the main dataset keyword from this request.

            Rules:
              - Return 1-3 words only
              - No sentences
              - No punctuation
            - No explanations

           Request: {state['user_query']}

           Example outputs:
             netflix
             titanic
             iris
          """
    response = llm.invoke(prompt)
    dataset_name = response.content.strip().lower()

    results = kaggle_tools.search_datasets(dataset_name, max_results=3)
    if not results or "error" in results[0]:
        state["message"].append("❌ Dataset search failed")
        results = kaggle_tools.search_datasets("netflix", max_results=3)

    state["search_results"] = results
    state["messages"].append(f"🔍 Found {len(results)} datasets")

    return state


# ================================
# NODE 3: DOWNLOAD
# ================================
def download_dataset(state: AgentState) -> AgentState:
    results = state["search_results"]

    if results and "error" not in results[0]:

        
        dataset_ref = None
        
        for ds in results:
            test_download = kaggle_tools.download_dataset(ds["ref"])
            if test_download["csv_files"]:
                dataset_ref = ds["ref"]
                state["download_result"] = test_download
                break
        if not dataset_ref:
            state["messages"].append("❌ No CSV-based dataset found")
            return state



        state["selected_dataset"] = dataset_ref

        download_result = kaggle_tools.download_dataset(dataset_ref)
        state["download_result"] = download_result

        if download_result["status"] == "success" and download_result["csv_files"]:
            csv_file = download_result["csv_files"][0]
            state["csv_file_path"] = os.path.join(
                download_result["path"], csv_file
            )
            state["messages"].append(f"📥 Downloaded: {dataset_ref}")
        else:
            state["messages"].append("❌ No CSV found")
    else:
        state["messages"].append("❌ Dataset search failed")

    return state


# ================================
# NODE 4: LOAD & ANALYZE
# ================================
def load_and_analyze(state: AgentState) -> AgentState:
    load_result = data_tools.load_csv(state["csv_file_path"])
    state["load_result"] = load_result

    if load_result["status"] == "success":
        analysis = data_tools.analyze_data()
        state["analysis_result"] = analysis

        missing = sum(analysis["analysis"]["missing_values"].values())
        duplicates = analysis["analysis"]["duplicates"]

        state["messages"].append(
            f"📂 Loaded {load_result['rows']} rows | Missing: {missing} | Duplicates: {duplicates}"
        )
    else:
        state["messages"].append("❌ Failed to load CSV")

    return state


# ================================
# NODE 5: CLEAN
# ================================
def clean_data(state: AgentState) -> AgentState:
    clean_result = data_tools.clean_data()
    state["clean_result"] = clean_result

    if clean_result["status"] == "success":
        state["messages"].append(
            f"🧹 Cleaned | Removed {clean_result['duplicates_removed']} duplicates"
        )
    else:
        state["messages"].append("❌ Cleaning failed")

    return state


# ================================
# NODE 6: RESEARCH REPORT
# ================================
def generate_research_report(state: AgentState) -> AgentState:
    summary_result = data_tools.generate_data_summary()

    if summary_result["status"] != "success":
        state["messages"].append("❌ Failed to generate data summary")
        return state

    summary = summary_result["summary"]

    prompt = f"""
    You are a senior data analyst.

    Dataset Summary:
    Rows: {summary['rows']}
    Columns: {summary['columns']}
    Missing % per column: {summary['missing_percentage']}
    Top categorical values: {summary['top_values']}

    Write a research report STRICTLY based on the provided statistics.
    Do NOT assume plots or analyses that are not explicitly present.
    If something was not computed, say it was not analyzed.

    - What the dataset represents
    - Key patterns and trends
    - Data quality observations
    - Analytical insights
    - Your own conclusions and opinions

    Clearly separate:
    - Observed facts (from data)
    - Interpretations (your reasoning)
    - Recommendations

    """

    response = llm.invoke(prompt)

    state["research_report"] = response.content
    state["messages"].append("📊 Research report generated")

    return state


# ================================
# NODE 7: EXPORT
# ================================
def export_to_excel(state: AgentState) -> AgentState:
    export_result = data_tools.export_to_excel()
    state["export_result"] = export_result

    if export_result["status"] == "success":
        state["messages"].append(f"📤 Excel exported")

        # Save research report
        report_path = "./data/research_report.txt"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(state["research_report"])

        state["messages"].append(f"📝 Research report saved: {report_path}")
    else:
        state["messages"].append("❌ Export failed")

    return state


# ================================
# BUILD GRAPH
# ================================
def create_agent():
    workflow = StateGraph(AgentState)

    workflow.add_node("plan", plan_task)
    workflow.add_node("search", search_dataset)
    workflow.add_node("download", download_dataset)
    workflow.add_node("load_analyze", load_and_analyze)
    workflow.add_node("clean", clean_data)
    workflow.add_node("research", generate_research_report)
    workflow.add_node("export", export_to_excel)

    workflow.set_entry_point("plan")

    workflow.add_edge("plan", "search")
    workflow.add_edge("search", "download")
    workflow.add_edge("download", "load_analyze")
    workflow.add_edge("load_analyze", "clean")
    workflow.add_edge("clean", "research")
    workflow.add_edge("research", "export")
    workflow.add_edge("export", END)

    return workflow.compile()


# ================================
# MAIN
# ================================
if __name__ == "__main__":
    print("🤖 Kaggle Research Agent Starting...\n")

    user_query = input("Enter your request: ")

    agent = create_agent()

    png_bytes = agent.get_graph().draw_mermaid_png()
    with open("agent_graph.png", "wb") as f:
        f.write(png_bytes)

    print("📊 Graph saved as agent_graph.png\n")
    print("🚀 Agent executing...\n")

    initial_state = {
        "user_query": user_query,
        "plan": "",
        "search_results": [],
        "selected_dataset": "",
        "download_result": {},
        "csv_file_path": "",
        "load_result": {},
        "analysis_result": {},
        "clean_result": {},
        "research_report": "",
        "export_result": {},
        "messages": [],
    }

    final_state = agent.invoke(initial_state)

    print("\n" + "=" * 50)
    print("EXECUTION LOG")
    print("=" * 50)
    for msg in final_state["messages"]:
        print(msg)

    print("\n✨ Agent finished!")
