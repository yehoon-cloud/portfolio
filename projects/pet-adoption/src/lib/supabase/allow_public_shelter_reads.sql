
DROP POLICY IF EXISTS "Shelters can view own data" ON public.shelters;

CREATE POLICY "Anyone can view shelter data"
ON public.shelters
FOR SELECT
USING (true);
