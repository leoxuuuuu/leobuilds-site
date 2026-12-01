// Poses are exported with the Blender stills so the fallback frames the same stations.
export async function loadPhotographs(resolveAsset) {
  const response = await fetch(resolveAsset('./assets/cameras.json'));
  if (!response.ok) throw new Error('Camera data could not load.');
  const records = await response.json();
  const url = (key) => resolveAsset('./assets/view-' + key + '.jpg');
  return {records,url};
}
