# Design decisions

Short notes on why DSA Lab is built the way it is.

## Algorithms run on the server and return steps
Each algorithm records a list of steps (`kind`, `data`, `focus`, `marks`, `note`). The browser only draws them, so one renderer per data kind covers every algorithm and the same traces power the visualizer and the quizzes. Runs are capped (50 values, 5000 steps) so nobody can make the server work forever.

## Quizzes store nothing
A quiz question is rebuilt from a signed token (HMAC with `SECRET_KEY`) holding the algorithm, input and a random nonce. The server sends only the steps up to the question, then regenerates the question to grade the answer. Algorithms never depend on Python's hash order, so the same nonce always gives the same question. A unique nonce per logged-in user blocks replaying an answer.

Known limit: the full trace is public through the run endpoint, so a learner can look answers up. That only cheats their own score.

## Accounts
Passwords use argon2id. Unknown emails still do a dummy hash so timing does not reveal which emails exist. Session tokens are random, only their SHA-256 is stored, and the cookie is HttpOnly, SameSite=Lax (Secure over HTTPS). Failed logins are rate limited per account and per address. Unsafe requests with a foreign `Origin` are refused.

## Progress
Every progress route takes the user from the session cookie. No route accepts a user id, so there is no way to ask for someone else's data.

## Not included on purpose
Running user code, email verification, password reset. Rate limits live in memory, so they reset on restart and are per process; fine for one instance, not for many.
