# 0008: Tasks

One pull request (`.claude/rules/one-pr-per-spec.md`). Each task is named by the test that
proves it.

- [x] **1. Loan arithmetic.** `core/mortgage.py`.
      Test: `tests/test_returns.py::test_monthly_payment_matches_the_documented_loans`,
      `::test_monthly_payment_without_interest_and_with_a_bad_term`, `::test_fifty_percent_rule`.
- [x] **2. Returns for four strategies.** `core/returns.py`.
      Test: `tests/test_returns.py::test_cash_purchase_matches_the_documented_output`,
      `::test_leverage_matches_the_documented_output`, `::test_brrrr_matches_the_documented_output`,
      `::test_fix_and_flip_and_inputs_match_the_documented_output`,
      `::test_no_cash_left_in_the_deal_reports_no_percentage`,
      `::test_missing_and_non_numeric_inputs_are_rejected`.
- [x] **3. Rehab cost.** `core/rehab.py`, `core/prices.py`.
      Test: `tests/test_rehab.py::test_documented_example_totals_51380_25`,
      `::test_a_repair_without_a_price_is_named_and_adds_nothing`, `::test_scope_by_condition`,
      `::test_description_tags_move_the_forced_air_system`,
      `::test_every_task_is_either_priced_or_listed_as_unpriced`.
- [x] **4. Photo label scores.** `core/photos.py`.
      Test: `tests/test_photos.py::test_scores_add_up_across_the_photos_of_a_room`.
- [x] **5. One listing in, rehab and returns out.** `core/analysis.py`, package root.
      Test: `tests/test_analysis.py::test_rehab_total_feeds_the_returns`,
      `::test_defaults_match_the_2022_service`, `tests/test_public_api.py::test_all_matches_snapshot`.
- [x] **6. Every surface.** CLI `analyze` and `photo-labels`, `POST /analyze`,
      `POST /photo-labels`, two MCP tools, the Property card in the terminal UI.
      Test: `tests/test_cli.py::test_analyze_prints_the_librarys_answer_for_the_example_listing`,
      `::test_photo_labels_prints_the_librarys_answer_for_the_example_photos`,
      `::test_analyze_and_photo_labels_report_bad_files_as_usage_errors`,
      `tests/rest/test_app.py::test_analyze_matches_library`, `::test_photo_labels_matches_library`,
      `tests/mcp_server/test_server.py::test_analyze_property_tool_matches_library`,
      `::test_score_photo_labels_tool_matches_library`,
      `tests/tui/test_app.py::test_analyze_button_shows_the_librarys_answer_for_a_listing_file`,
      `::test_score_photos_button_and_a_missing_file`,
      `tests/architecture/test_adapters.py::test_every_public_callable_is_on_every_surface_or_exempt`.
- [x] **7. Reference copy.** `reference/` with its README, scrubbed.
      Test: `tests/test_reference.py::test_reference_copy_carries_no_secrets_or_live_endpoints`,
      `::test_reference_notebooks_have_no_saved_outputs`,
      `::test_reference_leaves_out_the_agent_contact_collector`.
- [x] **8. Docs.** README, `docs/CALCULATORS.md`, `examples/`, CHANGELOG.
      Test: `tests/test_readme.py::test_first_screen_order`.
- [ ] **9. Follow-ups, not in this change.** Port `reference/remodel-api/remodel.ts`; fix the
      known behaviors one at a time; remove the template's `greet` example; redraw the banner.
