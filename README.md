# Wilson Maze Generator

A simple Python program to **visualize and understand Wilson’s maze generation algorithm**.

---

## About the Project

This program implements **Wilson’s algorithm** for maze generation.
The method builds a *uniform spanning tree* of the grid using **loop-erased random walks**:

* Start with one random cell in the maze.
* For each remaining cell, perform a random walk until reaching the maze tree.
* Erase loops as they form during the walk.
* Add the resulting path to the tree.

The result is a perfect maze where **every possible maze has equal probability**.

---

## Tech Stack

* **Language:** Python
* **Graphics:** Tkinter (Python’s standard GUI library)

---

## Repository Structure

```
Wilson-Maze-Generator/
 ├── main.py     # Implementation of Wilson's algorithm with Tkinter
 └── README.md   # Project documentation
```

---

## Demonstration

[Watch the demo video](https://github.com/user-attachments/assets/ad22fcea-3ab6-41c9-82ea-5f420cffa89e)
