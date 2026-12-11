-- LogAI: stores each uploaded log file and its AI analysis.
create table if not exists public.logs (
    id          bigint generated always as identity primary key,
    filename    text        not null,
    log_text    text        not null,
    analysis    text        not null,
    created_at  timestamptz not null default now()
);

create index if not exists logs_created_at_idx on public.logs (created_at desc);

-- Lock the table down: only the backend (service_role key) can read/write.
alter table public.logs enable row level security;
