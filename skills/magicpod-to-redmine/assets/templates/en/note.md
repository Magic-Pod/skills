Failed in batch run {{batch_run_link}}.

* Test run: {{test_run_link}}
{{#pattern}}
* Run pattern: {{pattern}}
{{/pattern}}
{{#data_pattern_number}}
* Data pattern: {{data_pattern_number}}
{{/data_pattern_number}}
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
{{#error_message}}

### Error message
```
{{error_message}}
```
{{/error_message}}
