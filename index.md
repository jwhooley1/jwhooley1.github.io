---
layout: default
title: Justin Whooley
---

# Justin Whooley

## CS 499 Computer Science Capstone, SNHU

#### Professional assessment

##### 1. Professional self-assessment

This program kept handing me a working problem and asking me to leave something a person could use. The job I want is in cybersecurity. I want to work on who can get to the data, how secrets are stored, and what happens when input is not trusted. The ePortfolio made me go back to old work and fix it. If a search is wrong, or a password is sitting in a file, that is mine to fix.

Most of my classes were just me. I still had to build the program so it was maintainable. The database code stays in one class. The page asks that class for the data. The tests check the filters, the ranking, and who is allowed to do what. The README says how to run it. That is the part I would hand to someone else without having to walk them through the files.

In CS-340 the assignment was for a rescue group that needed dogs for different jobs. I had to turn that into filters a coordinator could use without reading the code. The README says what the program does. A viewer can read the animals. A coordinator can add notes. An admin can change the records. Those three jobs do not get the same buttons. On a security job, that split is the point. People should only be able to do what their role allows.

Data structures taught me that how I store the data changes how much work the program does. A long list of matches had to become a short ranked list. Grouping the dogs by breed lets a search skip the other breeds. Keeping only the 10 best scores means the program does not sort every match. I counted how many records each way checked. A shortcut only counts if that number goes down and the answer stays the same.

CS-340 also taught me to look for quiet bugs before I say a feature works. The age filter looked fine and was still wrong, because the minimum age got thrown away. A search that ran on the class, instead of on the open connection, never reached the data.

The security work on this app is the part I want to keep doing. I used to leave a username and password in the program. I moved the database address and the passwords into a file that stays off git. People have to sign in. Only an admin can add, change, or delete records. Notes stay with the coordinator and the admin. Text from the database gets cleaned before it shows on the page, so a name cannot turn into code in the browser. Decide who can do what, and keep secrets out of the code.

##### 2. How the artifacts fit together

The technical piece that follows is the Grazioso Salvare site. It started about two years ago as a CS-340 dashboard and a MongoDB class. In this course I turned it into a small site with a login.

One part is the software design. A viewer can read the animals, a coordinator can add notes, and an admin can change the records. The page, the tests, and the README keep that split clear.

The other part is the ranking. People filter dogs for three rescue jobs and get the 10 closest age matches. That uses a breed map, an age score, and a heap that holds those 10. The tests show that path checks fewer animals than looking at every dog, and the best dog stays the same.

Together they are an application someone can run, a search that still returns the right dog, and access rules that keep each person inside their job.

#### Project 1: Software engineering and design

This artifact is Grazioso Salvare. A coordinator uses it to look up shelter dogs for water rescue, mountain or wilderness rescue, and disaster or individual tracking.

The original is a Jupyter dashboard and a Python class that reads and writes the animals in MongoDB.

[Original code.](https://github.com/jwhooley1/jwhooley1.github.io/tree/main/cs340%28original%29/Project%202)

The first enhancement keeps that lookup and rebuilds it as a web application. The page, the server, and the database class are separate, and each user sees only the actions for their role.

[First Enhancement report.](cs340-first-enhancement/cs340-first-enhancement/EnhancementOneNarrative.md)

[First Enhancement code.](https://github.com/jwhooley1/jwhooley1.github.io/tree/main/cs340-first-enhancement/cs340-first-enhancement)

#### Project 2: Algorithms and data structures

This enhancement builds on Grazioso Salvare. The old search returned a long list of matching dogs. The new version groups dogs by breed, scores each dog by how close it is to the middle of the rescue age range, and keeps only the top 10.

[Second enhancement report.](EnhancementTwoNarrative.md)  

[Second enhancement code.](https://github.com/jwhooley1/jwhooley1.github.io/tree/main/cs340-second-enhancement)

#### Project 3: Databases

This artifact is QuantigrationUpdates from DAD 220. It stores customers, orders, and returns for a network-switch company. The enhancement moves product text onto its own table, stores states as codes with required keys, and adds a view that reports each SKU's share of returns.

[Third enhancement report.](EnhancementThreeNarrative.md)  

[See the third enhancement code.](https://github.com/jwhooley1/jwhooley1.github.io/tree/main/dad-third-enhancement)