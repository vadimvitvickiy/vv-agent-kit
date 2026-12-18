# Local PostgreSQL onboarding

First identify the actual migration tool, SQL dialect, service and database.
An application using an external service does not automatically need Compose.

- [compose.yaml](compose.yaml) is a local example with PostgreSQL, a migration
  service and optional Redis. Preserve existing volumes and service definitions.
  Check versions, loopback ports and migration paths. Use `docker compose config
  --quiet` to validate the selected configuration without starting containers.
- [db.sh](scripts/db.sh) assumes those service names and migration commands.
  Verify the Docker context, effective environment and resolved database before
  using it. `up` can pull images and create volumes. With permission, verify
  readiness and `status` against an isolated development database. A local
  shell, reset guard or variable name is not proof of the destination.
- For a forward PostgreSQL migration, run `squawk path/to/migration.sql` when
  available. Review locks, rewrites, concurrent indexes, constraints and rollout
  compatibility. Record the reason for any accepted finding. Check rollback
  separately; do not treat a successful lint as evidence that data survives.

Never reset, seed, roll back or apply migrations as an onboarding smoke test.
Use read-only access for inspection. Destructive work needs explicit approval
of the actual target and operation, plus a verified recovery path. Do not
bypass a refusal to make a check pass.
