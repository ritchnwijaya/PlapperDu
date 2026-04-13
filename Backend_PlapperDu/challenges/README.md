# Challenges (Herausforderungen) App

This app manages the Duolingo-style challenge path for parents to practice with their children.

## Models

### Challenge
- **Purpose**: Represents a practice task/challenge on the learning path
- **Structure**: 
  - `connected_module`: Link to LearningModule
  - `calendar_week`: Relative week number in the program (Week 1, 2, ...)
  - `year`: Optional year for date-specific challenges
- **Fields__:
  - `title`, `description`: Challenge information
  - `instructions`: Step-by-step guide for parents
  - `tips`: Additional advice
  - Media: `icon`, `image`, `audio`
