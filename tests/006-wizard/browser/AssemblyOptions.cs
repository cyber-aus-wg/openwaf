using Xunit;

// Each class starts its own Chromium and loads the WebAssembly card host. Run them one at a time so that
// a loaded machine cannot push a card past its wait.
[assembly: CollectionBehavior(DisableTestParallelization = true)]
