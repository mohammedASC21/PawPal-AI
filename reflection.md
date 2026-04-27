# Reflection and Ethics

## What are the limitations or biases in your system?

PawPal AI is helpful for organizing pet-care tasks, but it has clear limitations. The system is not a veterinarian, so it should not be used to diagnose pets, decide medication dosages, or make medical decisions. It can remind a user that medication is important, but it cannot know whether a medication is correct, whether a pet is having side effects, or whether a situation is an emergency.

Another limitation is that the RAG knowledge base is small. It includes general guidance about topics like feeding, walking, grooming, medication safety, and health reminders, but it cannot cover every species, breed, age, medical condition, or owner situation. Because of that, the retrieved guidance may be useful as a reminder, but it should not be treated as complete expert advice.

The system can also have bias in how it prioritizes tasks. For example, it may give extra weight to tasks with words like “medicine,” “health,” or “feeding,” even if the real-life situation is more complicated. It may also work better when the user writes clear task names, such as “Give Buddy medication,” and worse when the task is vague, like “help Buddy.” This means the quality of the AI plan depends partly on how clearly the user enters information.

## Could your AI be misused, and how would you prevent that?

Yes, PawPal AI could be misused if someone treats it like a veterinary medical tool instead of a scheduling assistant. For example, a user might rely on the app to make decisions about illness, medication changes, diet problems, or emergency care. That would be risky because the app is only designed to organize tasks and explain scheduling decisions.

To prevent this, I included a clear guardrail message in the app explaining that PawPal AI is not a veterinarian. The system should remind users to contact a veterinarian for medication, illness, diet, or emergencies. I also designed the AI to avoid giving dosage instructions or medical treatment recommendations. The safest role for this system is to help users remember and organize care tasks, not replace professional advice.

Another way to reduce misuse is through transparency. The app shows retrieved guidance, warnings, explanations, and a confidence score so the user can review the plan instead of blindly trusting it. The user stays responsible for the final decision.

## What surprised you while testing your AI's reliability?

What surprised me most was how much the reliability depended on small details in the task wording. When a task had a clear title like “Morning walk” or “Give medication,” the classifier and retriever usually worked well. The system could match the task to the right category and retrieve useful guidance. But when the task wording was vague, the retriever had less useful information to work with, and the plan became less confident.

I was also surprised by how important fallback behavior was. At first, it felt like using OpenAI would be the main AI feature, but testing showed that the app also needs to work when OpenAI is not configured. The fallback planning logic made the project more reliable because it allowed the app to still generate a plan, run tests, and explain decisions without depending completely on an external API.

Testing also made me realize that an AI output can look polished even when it has problems. That is why conflict warnings, confidence scoring, retrieved context, and automated tests are important. They help show whether the system is actually behaving correctly, not just producing nice-looking text.

## Describe your collaboration with AI during this project.

I used AI as a coding and design assistant throughout the project, but I did not accept every suggestion automatically. AI helped me brainstorm how to turn my original PawPal+ scheduler into a more advanced final project using RAG, an agentic workflow, and reliability testing. It also helped me organize the system into separate modules, such as the care agent, retriever, LLM client, and data persistence layer.

One helpful AI suggestion was adding graceful fallback behavior for OpenAI. That made the project stronger because the app can still run even if the API key is missing. This was important for reliability and for making the project easier for someone else to run from GitHub.

One flawed or risky AI suggestion was trying to add too many advanced features too quickly. At one point, the project started becoming too broad, with many features being added at once. I had to slow down and make sure the system still made sense, stayed connected to the original PawPal+ project, and remained testable. This reminded me that AI can be very useful for ideas, but I still need to use my own judgment to decide what belongs in the final product.

Overall, this project taught me that AI engineering is not only about building something that works once. It is about building a system that is understandable, testable, safe, and useful for the person using it.