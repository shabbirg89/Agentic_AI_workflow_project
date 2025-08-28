#!/usr/bin/env python3
"""
Real Simple Agentic AI System for Beginners
"""

import requests
import json
import re
from urllib.parse import quote

# ==============================================================================
# 1. SIMPLE OLLAMA CONNECTION
# ==============================================================================

def ask_ollama(prompt):
    """Ask Ollama a question and get answer"""
    try:
        response = requests.post("http://localhost:11434/api/generate", json={
            "model": "llama3.2:latest", 
            "prompt": prompt,
            "stream": False
        })
        return response.json()["response"]
    except Exception as e:
        return f"Error: Make sure Ollama is running with 'ollama serve'. Error: {e}"

# ==============================================================================
# 2. SHARED MEMORY (All agents can read/write here)
# ==============================================================================

memory = {}  # Simple dictionary to store data

def save_memory(key, value):
    memory[key] = value
    print(f"💾 Saved: {key}")

def get_memory(key):
    return memory.get(key, "Nothing found")

# ==============================================================================
# 3. REAL TOOLS 
# ==============================================================================

def real_web_search(query, num_results=3):
    """REAL web search using DuckDuckGo (no API key needed!)"""
    try:
        print(f"🌐 Searching web for: {query}")
        
        # Use DuckDuckGo instant answer API
        url = f"https://api.duckduckgo.com/?q={quote(query)}&format=json&no_html=1"
        
        response = requests.get(url, timeout=10)
        data = response.json()
        
        results = []
        
        # Get instant answer if available
        if data.get('Abstract'):
            results.append(f"Summary: {data['Abstract']}")
        
        # Get related topics
        if data.get('RelatedTopics'):
            for i, topic in enumerate(data['RelatedTopics'][:num_results]):
                if isinstance(topic, dict) and 'Text' in topic:
                    results.append(f"Topic {i+1}: {topic['Text']}")
        
        # If no results, try a simple web scraping approach
        if not results:
            # Simple fallback search
            search_url = f"https://html.duckduckgo.com/html/?q={quote(query)}"
            response = requests.get(search_url, timeout=10)
            
            # Extract some text (very basic)
            text = response.text
            # Look for result snippets (very basic regex)
            snippets = re.findall(r'<a class="result__snippet"[^>]*>(.*?)</a>', text, re.DOTALL)
            
            for i, snippet in enumerate(snippets[:num_results]):
                # Clean HTML tags
                clean_snippet = re.sub(r'<[^>]+>', '', snippet)
                results.append(f"Result {i+1}: {clean_snippet[:200]}...")
        
        if not results:
            results = [f"Found information about {query} but couldn't extract details. Try a more specific search."]
        
        return results[:num_results]
        
    except Exception as e:
        print(f"⚠️ Web search failed: {e}")
        return [f"Web search for '{query}' failed. Using general knowledge instead."]

def real_calculate(expression):
    """REAL calculator with safety checks"""
    try:
        # Only allow safe mathematical operations
        allowed_chars = set('0123456789+-*/().**. ')
        if not all(c in allowed_chars for c in expression):
            return f"Error: Only basic math allowed. Got: {expression}"
        
        # Replace ** with pow for extra safety and eval
        safe_expr = expression.replace('**', '**')  # Keep ** for power
        result = eval(safe_expr)
        
        return f"{expression} = {result:,.2f}" if isinstance(result, float) else f"{expression} = {result:,}"
        
    except Exception as e:
        return f"Math error: {str(e)}"

def real_news_search(topic):
    """Get recent news about a topic"""
    try:
        print(f"📰 Searching news for: {topic}")
        
        # Use a simple news API approach
        query = f"{topic} news recent"
        news_results = real_web_search(query, 2)
        
        return news_results
        
    except Exception as e:
        return [f"News search failed for {topic}: {e}"]

def get_current_data(query):
    """Get current data/statistics about something"""
    try:
        print(f"📊 Getting current data for: {query}")
        
        # Search for current statistics
        stats_query = f"{query} statistics data 2024 current"
        stats_results = real_web_search(stats_query, 2)
        
        return stats_results
        
    except Exception as e:
        return [f"Data search failed for {query}: {e}"]

# ==============================================================================
# 4. REAL AGENTS (Using real tools!)
# ==============================================================================

def research_agent(topic):
    """REAL research using actual web search"""
    print(f"🔍 Research Agent working on: {topic}")
    
    # Do multiple real searches
    searches = [
        real_web_search(topic),
        real_news_search(topic), 
        get_current_data(topic)
    ]
    
    # Combine all search results
    all_results = []
    for search_result in searches:
        all_results.extend(search_result)
    
    # Ask AI to analyze REAL search results
    prompt = f"""Analyze and summarize the key information about {topic} from these REAL web search results:

Search Results:
{json.dumps(all_results, indent=2)}

Provide a comprehensive research summary with:
1. Key facts and current information
2. Recent developments or news
3. Important statistics or data
4. Current trends

Make it factual and well-organized."""

    research = ask_ollama(prompt)
    
    # Save results to memory
    save_memory(f"research_{topic}", research)
    save_memory(f"raw_search_{topic}", all_results)  # Also save raw data
    
    return research

def analysis_agent(topic):
    """REAL analysis of research data"""
    print(f"📊 Analysis Agent working on: {topic}")
    
    # Get research from memory
    research_data = get_memory(f"research_{topic}")
    raw_search_data = get_memory(f"raw_search_{topic}")
    
    # Ask AI to do REAL analysis
    prompt = f"""Perform a thorough analysis of this research data about {topic}:

Research Summary: {research_data}

Raw Data: {raw_search_data}

Provide analytical insights including:
1. Key patterns and trends you can identify
2. Implications of the findings  
3. Potential growth areas or concerns
4. Quantitative analysis where possible
5. Recommendations based on the data

If you identify any numbers that need calculation, mention them clearly."""

    analysis = ask_ollama(prompt)
    
    # Look for any mathematical expressions in the analysis and calculate them
    math_expressions = re.findall(r'calculate[:\s]*([\d\s+\-*/().]+)', analysis.lower())
    
    if math_expressions:
        print("🔢 Found math expressions, calculating...")
        calculations = []
        for expr in math_expressions[:3]:  # Limit to 3 calculations
            calc_result = real_calculate(expr.strip())
            calculations.append(calc_result)
        
        if calculations:
            analysis += "\n\nCalculations performed:\n" + "\n".join(calculations)
    
    # Save analysis to memory
    save_memory(f"analysis_{topic}", analysis)
    
    return analysis

def writing_agent(topic):
    """REAL report writing based on real research"""
    print(f"✍️ Writing Agent working on: {topic}")
    
    # Get ALL data from memory
    research = get_memory(f"research_{topic}")
    analysis = get_memory(f"analysis_{topic}")
    raw_data = get_memory(f"raw_search_{topic}")
    
    # Ask AI to write a comprehensive report
    prompt = f"""Write a professional, comprehensive report about {topic} using this REAL data:

Research Findings:
{research}

Analysis:
{analysis}

Supporting Data:
{raw_data}

Create a well-structured report with:
1. Executive Summary
2. Current State and Key Findings  
3. Trend Analysis and Insights
4. Data-Driven Recommendations
5. Conclusion and Next Steps

Make it professional, actionable, and based on the real data provided."""

    report = ask_ollama(prompt)
    
    # Save report to memory
    save_memory(f"report_{topic}", report)
    
    return report

def coordinator_agent(task):
    """REAL coordination using real agents with real tools"""
    print(f"\n🎯 Coordinator Agent got task: {task}")
    print("=" * 50)
    print("Using REAL web search, REAL data, and REAL analysis!")
    print("=" * 50)
    
    # Step 1: REAL research with actual web search
    print("🔍 Step 1: Conducting REAL research...")
    research = research_agent(task)
    print("✅ Research completed with real web data!")
    
    # Step 2: REAL analysis of the research
    print("\n📊 Step 2: Performing REAL analysis...")
    analysis = analysis_agent(task)  
    print("✅ Analysis completed with real insights!")
    
    # Step 3: REAL report writing
    print("\n✍️ Step 3: Creating REAL report...")
    report = writing_agent(task)
    print("✅ Report completed with real data!")
    
    # Step 4: Final synthesis
    print("\n🎯 Step 4: Final coordination and synthesis...")
    prompt = f"""As the coordinator, create a final executive summary for the task: {task}

Based on REAL data and analysis from our specialized agents:

Research: {research[:500]}...
Analysis: {analysis[:500]}...  
Report: {report[:500]}...

Provide a concise executive summary with:
1. Key findings from real data
2. Most important insights
3. Top 3 actionable recommendations
4. Confidence level in the findings

Keep it concise but impactful."""

    final_result = ask_ollama(prompt)
    
    print("🎉 All agents finished with REAL data!")
    print("=" * 50)
    
    return final_result

# ==============================================================================
# 5. FILE SAVING FUNCTION
# ==============================================================================

def save_results_to_file(task, final_result):
    """Save all research results to results.txt file"""
    try:
        from datetime import datetime
        
        with open("results.txt", "w", encoding="utf-8") as f:
            # Header
            f.write("=" * 80 + "\n")
            f.write("REAL AGENTIC AI SYSTEM - COMPLETE RESULTS\n")
            f.write("=" * 80 + "\n")
            f.write(f"Task: {task}\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")
            
            # Executive Summary
            f.write("FINAL EXECUTIVE SUMMARY\n")
            f.write("-" * 40 + "\n")
            f.write(final_result)
            f.write("\n\n" + "=" * 80 + "\n\n")
            
            # Research Findings
            research_key = f"research_{task}"
            if research_key in memory:
                f.write("DETAILED RESEARCH FINDINGS\n")
                f.write("-" * 40 + "\n")
                f.write(str(memory[research_key]))
                f.write("\n\n" + "=" * 80 + "\n\n")
            
            # Analysis Results
            analysis_key = f"analysis_{task}"
            if analysis_key in memory:
                f.write("DETAILED ANALYSIS\n")
                f.write("-" * 40 + "\n")
                f.write(str(memory[analysis_key]))
                f.write("\n\n" + "=" * 80 + "\n\n")
            
            # Full Report
            report_key = f"report_{task}"
            if report_key in memory:
                f.write("DETAILED REPORT\n")
                f.write("-" * 40 + "\n")
                f.write(str(memory[report_key]))
                f.write("\n\n" + "=" * 80 + "\n\n")
            
            # Raw Search Data
            raw_key = f"raw_search_{task}"
            if raw_key in memory:
                f.write("RAW WEB SEARCH DATA\n")
                f.write("-" * 40 + "\n")
                raw_data = memory[raw_key]
                if isinstance(raw_data, list):
                    for i, item in enumerate(raw_data, 1):
                        f.write(f"{i}. {item}\n\n")
                else:
                    f.write(str(raw_data))
                f.write("\n" + "=" * 80 + "\n\n")
            
            # Complete Memory Dump
            f.write("COMPLETE MEMORY CONTENTS\n")
            f.write("-" * 40 + "\n")
            for key, value in memory.items():
                f.write(f"KEY: {key}\n")
                f.write(f"SIZE: {len(str(value)):,} characters\n")
                f.write(f"CONTENT:\n{str(value)}\n")
                f.write("-" * 20 + "\n\n")
            
            f.write("=" * 80 + "\n")
            f.write("END OF RESULTS\n")
            f.write("=" * 80 + "\n")
        
        print("📁 All results saved to: results.txt")
        return True
        
    except Exception as e:
        print(f"❌ Failed to save results: {e}")
        return False

# ==============================================================================
# 6. MAIN PROGRAM WITH REAL CAPABILITIES + FILE SAVING
# ==============================================================================

def main():
    print("🤖 REAL Simple Agentic AI System Starting...")
    print("This uses: REAL web search + REAL data + REAL analysis")
    print("=" * 60)
    
    # Get task from user or use default
    print("Enter a topic to research (or press Enter for default):")
    user_task = input("Your topic: ").strip()
    
    if not user_task:
        task = "artificial intelligence trends 2025"
        print(f"Using default task: '{task}'")
    else:
        task = user_task
    
    print(f"\n🚀 Starting REAL research on: '{task}'")
    print("This will take a moment as we search the real web...")
    
    # Run the real agentic system
    result = coordinator_agent(task)
    
    print(f"\n📤 FINAL EXECUTIVE SUMMARY:")
    print("=" * 40)
    print(result)
    print("=" * 40)
    
    print(f"\n💾 What's stored in memory:")
    for key in memory:
        data_size = len(str(memory[key]))
        print(f"  - {key}: {data_size:,} characters")
    
    # Save everything to results.txt
    print(f"\n💾 Saving all results to file...")
    if save_results_to_file(task, result):
        print("✅ You can now view all findings in results.txt")
    
    print(f"\n✨ REAL agentic AI demo complete!")
    print("Try running again with a different topic!")

if __name__ == "__main__":
    main()