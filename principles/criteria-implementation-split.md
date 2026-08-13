# The Criteria / Implementation Boundary Itself

> **Principle layer.** Independent of model, domain, and harness. The role table above is one
> instantiation of it in concrete models and tools; changing models or domains changes that table,
> **not this section**.

### The line is "implementation side / criteria side", not "code / not code"

Criteria-side artefacts — gate scripts, platform models, golden vectors — **are also code**, but they
exist **to judge whether the implementation is right**, so they must come from a different party than
the implementation. The reasoning is identical to "a golden vector's expected values are taken from the
document, not computed by the code under test":

> If one party writes both the driver and the peripheral model that judges it, **the model gets built
> around the driver's assumptions**. The driver believes an interrupt fires a certain way, the model is
> written to fire it that way, the two agree, the test passes.
> This is the same failure as "tests that cannot outrun their implementation", **but it is much harder
> to notice at the verification layer**: a unit test is at least visible, while a wrong platform model
> simply looks like "that is how the hardware behaves".

**Review is therefore crossed: neither side reviews its own.**

> **Field data** (one project, two modules, the same week — **single-project sample; read it as an
> illustration, not a statistic**): module A took all of its test criteria from the implementation, and
> cross-model review found **2 defects that would have affected real device behaviour**, **both of which
> had survived a fully green 38-case suite** — one of them explicitly asserted as *correct* by a case.
> Module B took its criteria from documents, external tools, and property checks; review found **0**.
> In the same period, one interface in the platform model had been built from the wrong variant (the
> address layout did not match), and **because no implementation used it yet, the criteria output was
> byte-identical before and after the fix — PASS either way**. Handing the criteria side to the other
> party caught that blocker the first time it was actually exercised.
> The two modules differ in more than this one rule, so the comparison **cannot isolate its effect**.
> One thing it does establish: **when criteria and implementation share an author, "all tests green" is
> not evidence.**
