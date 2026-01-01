#!/usr/bin/env python3
"""
Simple Domain-Specific Chatbot - Llama-Based Educational Assistant
Chatbot specialized in a particular subject area
Author: Pranay M
"""

import ollama
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich.markdown import Markdown
import json
from typing import List, Dict

console = Console()

DOMAINS = {
    1: ("Chemistry", "chemical reactions, elements, compounds, molecular structures, lab techniques"),
    2: ("History", "historical events, civilizations, wars, cultural movements, historical figures"),
    3: ("Biology", "living organisms, cells, genetics, ecology, human anatomy"),
    4: ("Physics", "mechanics, thermodynamics, electricity, magnetism, quantum physics"),
    5: ("Mathematics", "algebra, calculus, geometry, statistics, number theory"),
    6: ("Literature", "literary analysis, authors, genres, literary devices, criticism"),
    7: ("Computer Science", "programming, algorithms, data structures, software engineering"),
    8: ("Economics", "markets, trade, fiscal policy, microeconomics, macroeconomics"),
    9: ("Psychology", "behavior, cognition, mental health, developmental psychology"),
    10: ("Philosophy", "ethics, logic, metaphysics, epistemology, major philosophers")
}


class DomainChatbot:
    def __init__(self, model: str = "llama3.2"):
        self.model = model
        self.domain = None
        self.domain_description = None
        self.conversation_history = []
        self.knowledge_base = []
    
    def set_domain(self, domain: str, description: str):
        self.domain = domain
        self.domain_description = description
        self.conversation_history = []
    
    def chat(self, user_message: str) -> dict:
        system_prompt = f"""You are an expert {self.domain} tutor and assistant. Your expertise includes: {self.domain_description}.

Guidelines:
- Provide accurate, educational responses about {self.domain}
- Use clear explanations suitable for students
- Include examples and analogies when helpful
- Cite relevant theories, principles, or historical facts
- Encourage deeper learning with follow-up questions
- Correct misconceptions gently but clearly
- Stay focused on {self.domain} topics

Previous conversation context:
{json.dumps(self.conversation_history[-5:], indent=2) if self.conversation_history else "None"}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        response = ollama.chat(model=self.model, messages=messages)
        assistant_response = response['message']['content']
        
        # Save to history
        self.conversation_history.append({
            "user": user_message,
            "assistant": assistant_response[:500]
        })
        
        return {
            "domain": self.domain,
            "user_query": user_message,
            "response": assistant_response,
            "follow_up_suggestions": self._generate_follow_ups(user_message)
        }
    
    def _generate_follow_ups(self, query: str) -> List[str]:
        prompt = f"""Based on this {self.domain} question: "{query}"

Suggest 3 brief follow-up questions the student might ask to deepen understanding.
Return as JSON: {{"follow_ups": ["question1", "question2", "question3"]}}"""
        
        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        try:
            result = self._parse_json(response['message']['content'])
            return result.get('follow_ups', [])
        except:
            return []
    
    def explain_concept(self, concept: str, level: str = "intermediate") -> dict:
        prompt = f"""Explain this {self.domain} concept at a {level} level:

Concept: {concept}

Return JSON:
{{
    "concept": "{concept}",
    "domain": "{self.domain}",
    "level": "{level}",
    "definition": "clear definition",
    "explanation": "detailed explanation",
    "key_points": ["main takeaways"],
    "examples": ["practical examples"],
    "analogies": ["helpful analogies"],
    "common_misconceptions": ["things students get wrong"],
    "related_concepts": ["connected topics"],
    "study_tips": ["how to remember/understand this"]
}}"""

        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return self._parse_json(response['message']['content'])
    
    def quiz_me(self, topic: str, difficulty: str = "medium") -> dict:
        prompt = f"""Create a quiz question about {topic} in {self.domain} at {difficulty} difficulty.

Return JSON:
{{
    "topic": "{topic}",
    "difficulty": "{difficulty}",
    "question": "the question",
    "question_type": "multiple_choice/short_answer/true_false",
    "options": ["A) option", "B) option", "C) option", "D) option"],
    "correct_answer": "letter or answer",
    "explanation": "why this is correct",
    "hint": "helpful hint if struggling",
    "related_concept": "what to review if wrong"
}}"""

        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return self._parse_json(response['message']['content'])
    
    def summarize_topic(self, topic: str) -> dict:
        prompt = f"""Provide a comprehensive summary of {topic} in {self.domain}.

Return JSON:
{{
    "topic": "{topic}",
    "domain": "{self.domain}",
    "overview": "brief overview",
    "key_facts": ["important facts"],
    "timeline": ["chronological events if applicable"],
    "important_figures": ["key people/scientists/etc"],
    "formulas_rules": ["key formulas or rules if applicable"],
    "applications": ["real-world applications"],
    "current_relevance": "why this matters today",
    "further_reading": ["suggested topics to explore"]
}}"""

        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return self._parse_json(response['message']['content'])
    
    def compare_concepts(self, concept1: str, concept2: str) -> dict:
        prompt = f"""Compare and contrast these {self.domain} concepts:

Concept 1: {concept1}
Concept 2: {concept2}

Return JSON:
{{
    "concept_1": "{concept1}",
    "concept_2": "{concept2}",
    "similarities": ["what they have in common"],
    "differences": ["how they differ"],
    "comparison_table": {{
        "aspect": {{"concept_1": "value", "concept_2": "value"}}
    }},
    "when_to_use_each": "guidance on application",
    "common_confusion": "why students mix these up",
    "memory_tip": "how to remember the difference"
}}"""

        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return self._parse_json(response['message']['content'])
    
    def _parse_json(self, content: str) -> dict:
        try:
            start = content.find('{')
            end = content.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(content[start:end])
        except:
            pass
        return {"raw_response": content}


def display_menu():
    table = Table(title="🤖 Domain-Specific Chatbot", show_header=True)
    table.add_column("Option", style="cyan", width=6)
    table.add_column("Feature", style="green")
    table.add_column("Description", style="white")
    
    table.add_row("1", "Chat", "Ask questions about the domain")
    table.add_row("2", "Explain Concept", "Get detailed explanation")
    table.add_row("3", "Quiz Me", "Test your knowledge")
    table.add_row("4", "Summarize Topic", "Get topic summary")
    table.add_row("5", "Compare Concepts", "Compare two concepts")
    table.add_row("6", "Change Domain", "Switch subject area")
    table.add_row("7", "View History", "See conversation history")
    table.add_row("0", "Exit", "Close application")
    
    console.print(table)


def main():
    console.print(Panel.fit(
        "[bold blue]🤖 Domain-Specific Educational Chatbot[/bold blue]\n"
        "[green]AI-Powered Subject Expert Assistant[/green]\n"
        "[dim]Author: Pranay M[/dim]",
        border_style="blue"
    ))
    
    chatbot = DomainChatbot()
    
    # Initial domain selection
    console.print("\n[bold]Select a Subject Domain:[/bold]")
    for num, (domain, desc) in DOMAINS.items():
        console.print(f"  {num}: {domain}")
    domain_num = IntPrompt.ask("Choose domain", default=1)
    domain, desc = DOMAINS.get(domain_num, DOMAINS[1])
    chatbot.set_domain(domain, desc)
    console.print(f"[green]✓ Domain set to {domain}[/green]")
    
    while True:
        display_menu()
        console.print(f"[dim]Current Domain: {chatbot.domain}[/dim]")
        
        choice = Prompt.ask("\n[cyan]Select option[/cyan]", default="0")
        
        if choice == "0":
            console.print("[yellow]Goodbye! Keep learning! 🤖[/yellow]")
            break
        
        elif choice == "6":
            console.print("\n[bold]Available Domains:[/bold]")
            for num, (domain, desc) in DOMAINS.items():
                console.print(f"  {num}: {domain}")
            domain_num = IntPrompt.ask("Choose domain", default=1)
            domain, desc = DOMAINS.get(domain_num, DOMAINS[1])
            chatbot.set_domain(domain, desc)
            console.print(f"[green]✓ Domain set to {domain}[/green]")
            continue
        
        elif choice == "7":
            if chatbot.conversation_history:
                for i, conv in enumerate(chatbot.conversation_history[-5:], 1):
                    console.print(f"\n[bold]Q{i}:[/bold] {conv['user'][:80]}...")
                    console.print(f"[dim]A:[/dim] {conv['assistant'][:100]}...")
            else:
                console.print("[dim]No conversation history.[/dim]")
            continue
        
        with console.status(f"[bold green]Consulting {chatbot.domain} expert..."):
            if choice == "1":
                question = Prompt.ask("Ask your question")
                result = chatbot.chat(question)
                console.print(Panel(Markdown(result['response']), title="💬 Response"))
                if result.get('follow_up_suggestions'):
                    console.print("\n[dim]Follow-up questions you might ask:[/dim]")
                    for q in result['follow_up_suggestions']:
                        console.print(f"  • {q}")
            
            elif choice == "2":
                concept = Prompt.ask("Concept to explain")
                level = Prompt.ask("Level", choices=["beginner", "intermediate", "advanced"], default="intermediate")
                result = chatbot.explain_concept(concept, level)
                console.print(Panel(Markdown(f"```json\n{json.dumps(result, indent=2)}\n```"),
                                   title="📖 Concept Explanation"))
            
            elif choice == "3":
                topic = Prompt.ask("Topic for quiz")
                difficulty = Prompt.ask("Difficulty", choices=["easy", "medium", "hard"], default="medium")
                result = chatbot.quiz_me(topic, difficulty)
                console.print(Panel(Markdown(f"**Question:** {result.get('question', 'N/A')}\n\n" +
                                            "\n".join(result.get('options', []))),
                                   title="❓ Quiz Question"))
                answer = Prompt.ask("Your answer")
                console.print(f"\n[bold]Correct Answer:[/bold] {result.get('correct_answer')}")
                console.print(f"[dim]Explanation:[/dim] {result.get('explanation')}")
            
            elif choice == "4":
                topic = Prompt.ask("Topic to summarize")
                result = chatbot.summarize_topic(topic)
                console.print(Panel(Markdown(f"```json\n{json.dumps(result, indent=2)}\n```"),
                                   title="📝 Topic Summary"))
            
            elif choice == "5":
                concept1 = Prompt.ask("First concept")
                concept2 = Prompt.ask("Second concept")
                result = chatbot.compare_concepts(concept1, concept2)
                console.print(Panel(Markdown(f"```json\n{json.dumps(result, indent=2)}\n```"),
                                   title="⚖️ Concept Comparison"))
        
        console.print("\n" + "="*50)


if __name__ == "__main__":
    main()
