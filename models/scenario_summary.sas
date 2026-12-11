/* Run from repository root after generating scenario_results.csv. */
data scenarios;
  infile "scenario_results.csv" dsd firstobs=2 truncover;
  input scenario revenue_usd;
run;
proc means data=scenarios n mean std min max p5 p95;
  var revenue_usd;
run;
