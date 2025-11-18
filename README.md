Inspired by Ed Thorp and Ken Griffin's first hedge fund in 1987, this project is an arbitrage calculator for pricing Asian bonds. It also allows comparisons against **Kynex Convertible Bonds**:

https://www.kynex.com/Kynex.Apps.Web/Analytics/Convertibles/Welcome

Kynex uses PDEs (partial differential equations) to model each incremental bond price step. Our approach instead uses a discrete model with a finite number of steps, which can be chosen arbitrarily for each bond being evaluated.
