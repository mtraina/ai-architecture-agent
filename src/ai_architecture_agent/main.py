import argparse
import asyncio
import os
import sys
from dotenv import load_dotenv

from ai_architecture_agent.agents.arch_agent import ArchitectureAgent

def main():
    # Load environment variables from .env
    load_dotenv()

    # Check for required environment variables
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY is not set in the environment or .env file.")
        sys.exit(1)

    model_name = os.getenv("GOOGLE_MODEL", "gemini-1.5-flash")

    parser = argparse.ArgumentParser(description="AI Architecture Review Agent CLI")
    parser.add_argument(
        "description", 
        type=str, 
        help="The architectural description to review."
    )
    parser.add_argument(
        "--model", 
        type=str, 
        default=model_name, 
        help=f"The Gemini model to use (default: {model_name})"
    )

    args = parser.parse_args()

    async def run_review():
        agent = ArchitectureAgent(model_name=args.model)
        try:
            print(f"Reviewing architecture using model: {args.model}...\n")
            review = await agent.review_architecture(args.description)
            
            print("--- Architecture Review Result ---")
            print(f"Summary: {review.summary}")
            print("\nStrengths:")
            for strength in review.strengths:
                print(f"  - {strength}")
            
            print("\nWeaknesses:")
            for weakness in review.weaknesses:
                print(f"  - {weakness}")
                
            print("\nRecommendations:")
            for rec in review.recommendations:
                print(f"  - {rec}")
                
            print(f"\nRisk Level: {review.risk_level}")
            print("----------------------------------")

        except Exception as e:
            print(f"Error during review: {e}")
            sys.exit(1)

    asyncio.run(run_review())

if __name__ == "__main__":
    main()
