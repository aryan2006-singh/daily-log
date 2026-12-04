# daily-log

One coding practice problem a day. A GitHub Actions workflow adds it around 09:00 IST.
The problem and empty solution file are committed automatically; solutions are written by hand.

## Daily use

```
git pull
# open today's file in solutions/ and solve it
git add solutions
git commit -m "Solve today's problem"
git push
```

## Run it yourself

```
python generate.py            # add today's problem
python -m unittest            # run the tests
gh workflow run daily.yml     # trigger the workflow now
```

## Adding problems

Append entries to `problems.json`. Add only at the end, because problems are used in order.
When the list runs out the workflow fails and says so.
