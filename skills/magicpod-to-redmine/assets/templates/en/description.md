### Summary
* Test case: {{test_case_link}}
* Test run: {{test_run_link}}
* Batch run: {{batch_run_link}}
* Status: {{status}}
{{#test_setting_name}}
* Test setting: {{test_setting_name}}
{{/test_setting_name}}
{{#pattern}}
* Run pattern: {{pattern}}
{{/pattern}}
{{#data_pattern_number}}
* Data pattern: {{data_pattern_number}}
{{/data_pattern_number}}
{{#branch}}
* Branch: {{branch}}
{{/branch}}
{{#started_at}}
* Run at: {{started_at}}
{{/started_at}}
{{#data_pattern_values}}

### Data pattern values
```
{{data_pattern_values}}
```
{{/data_pattern_values}}
{{#failed_step}}

### Failed step
```
{{failed_step}}
```
{{/failed_step}}
{{#failure_ui}}

### Failed UI element
{{failure_ui}}
{{/failure_ui}}
{{#error_message}}

### Error message
```
{{error_message}}
```
{{/error_message}}
{{#failure_analysis}}

### MagicPod failure analysis
{{failure_analysis}}
{{/failure_analysis}}
{{#notes}}

### Notes
{{notes}}
{{/notes}}

_This issue was created automatically by the magicpod-to-redmine skill._
