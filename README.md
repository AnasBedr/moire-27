# MOIRÉ-27
### Mechanical engineering benchmark · Photonics inspection tooling

A six-seat carrier comes back from a sensor harness replacement. Production has frozen the optics, preload and available motion budget. Recover the cold geometry, find where contact is lost, and choose the spacer arrangement and inspection cycle that give the smallest worst-case error under thermal memory.

| Project | Contents |
| --- | --- |
| [Engineering brief](instruction.md) | Commissioning request, output contract and 100-point scoring table |
| [Model sheet](environment/project/model.md) | Physical conventions, acceptance limits and cyclic state equations |
| [Input records](environment/project/) | Calibration logs, spring data, die map, thermal weights and spacer inventory |
| [Verifier](tests/check.py) | Standard-library replay and independent optimization |
| [Configuration](task.toml) | Six-hour agent timeout and resource limits |

## Local verification

From the repository root, use Python 3.12 to evaluate an independently prepared submission outside the repository.

```sh
python3 -I tests/check.py ../release.json ../reward.txt
```

The command prints component scores out of 100 and writes a normalized reward between 0 and 1. The verifier never executes the candidate file. Its input snapshot mirrors the eight CSVs shipped to the agent.

## Container smoke test

Use a Docker shell from this directory. The first run requires access to the Python base image. The empty submission should score zero.

```sh
docker build -t moire-27 environment
docker run --rm --network none -v "$PWD/tests:/tests:ro" moire-27 sh -c 'sh /tests/test.sh && cat /logs/verifier/reward.txt'
```

For a positive test, bind-mount a directory containing release.json at /app/files/moire-27/submission. A benchmark runner should expose the environment to the agent and mount tests only during verification.

## Scope

This is an original synthetic assessment with an idealized rigid-body model, generated records and fictional equipment. The date is part of the scenario. It does not claim validation on production hardware. Reference answers are distributed separately to reviewers. AI assistance was used to prepare the benchmark and its test materials.
