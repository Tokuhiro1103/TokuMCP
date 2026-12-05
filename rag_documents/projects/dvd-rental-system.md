# DVD Rental Management System: Toku's Algorithms Project in C# (QUT IFN664)

## What the DVD Rental Management System Is

For Assignment 1 of IFN664 Advanced Algorithms at QUT (May 2025), Toku built a console system for managing a movie DVD rental library in C#. Staff can add and remove DVDs and members and look up who is borrowing a title; members can browse movies in alphabetical order, borrow up to five DVDs (not two copies of the same title), return them and see the top three most borrowed movies. The submission also included pseudocode and theoretical and experimental efficiency analysis.

## Data Structures and Algorithms in the DVD Rental System

- The movie collection is Toku's own hash table keyed by title: a base-37 polynomial rolling hash with the division method, and linear probing for collisions. When a movie is removed, the entries after it are re-inserted so the probe chain is not broken.
- Members are stored in a manually managed array that doubles its size when full, because the assignment required arrays.
- The top three movies are found with a heap: build a max-heap and extract the maximum three times, instead of sorting everything.
- Alphabetical browsing uses insertion sort, which is fine for a small collection.

Toku can explain each choice, for example why deletion in linear probing needs re-insertion and why a heap suits a top-k problem.
