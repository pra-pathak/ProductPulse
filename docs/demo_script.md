# M3 demo · synthetic only

1. Start the [local stack](../README.md). Open http://127.0.0.1:3000 and choose **Explore read-only demo**. The eight reviews are an excerpt from the fictional file.
2. Download the synthetic CSV. Create a workspace. Leave custom product details blank, check the permission box and register the sample pair. Both products should be selected.
3. Select quick_commerce_v1.csv, never the labels sidecar. Check the synthetic authorization box. Choose **Preview rows**. Inspect the first 20 valid records. Expect 1,131 valid and zero rejected. No background job exists yet.
4. Choose **Confirm import of valid rows**. Watch the counts until succeeded. Expect 1,120 inserted, zero updated, 11 duplicates and zero rejected. Preview and confirm the same file again. It should show the original result without inserting more rows.
5. Optional failure path. In a separate fictional CSV use the following example. Preview should reject row 3. Confirm row 2. The final state is partial. Download the error report and verify it contains only the row number and reason.

```csv
product,text,rating,external_id
Demo Grocery A,Delivery was quick,5,example-1
Demo Grocery B,Box was damaged,8,example-2
```

After a fresh import, wait for **Analysis ready** and verify the processed count, unknown count and encoder. Import success and analysis readiness are separate. See the [M2 handoff](M2_HANDOFF.md) for recovery. Select **Open overview** to explore the original snapshot. The [M3 walkthrough](M3_HANDOFF.md) covers comparisons, evidence, trends, saving filtered selections and changing topics. Continue with the [M4 walkthrough](M4_HANDOFF.md) to pin evidence, check RICE, download both formats and verify removal in a disposable workspace.

For M5 follow the [copilot and planning walkthrough](M5_HANDOFF.md). Ask for a topic rate and examples, open the citation, change the product scope and verify the result against Overview. Place a reviewed opportunity on the board. Inspect Trends for screening eligibility. Keep simulated detector results separate from imported reviews.

## M6 recording

[Watch the 3-minute 37-second captioned walkthrough](media/ProductPulse.mp4) and compare the [saved brief](media/sample-brief.md) with the [case study](portfolio.md). The capture uses a disposable synthetic database. The exported UUIDs refer to that recording session and cannot resolve in a new workspace. For a fresh recording use make demo-video after installing the prerequisites in the [handoff](M6_HANDOFF.md).
