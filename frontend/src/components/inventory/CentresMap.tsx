import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

const blueIcon = L.icon({
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

// Red pin = "your" centre
const redIcon = L.icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
  iconRetinaUrl:
    'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

type Centre = {
  organisation_id: string;
  name: string;
  location_name?: string;
  latitude?: number;
  longitude?: number;
  type?: string;
  hub_organisation_id?: string;
};

function isMyCentre(
  c: Centre,
  highlightOrganisationId?: string,
  highlightHubId?: string,
  highlightLocationName?: string,
): boolean {
  if (highlightOrganisationId && c.organisation_id === highlightOrganisationId) return true;
  if (highlightHubId && c.organisation_id === highlightHubId) return true;
  if (
    highlightLocationName &&
    c.location_name &&
    c.location_name.trim().toLowerCase() === highlightLocationName.trim().toLowerCase()
  ) {
    return true;
  }
  return false;
}

export default function CentresMap({
  centres,
  stockByLocation,
  highlightOrganisationId,
  highlightHubId,
  highlightLocationName,
}: {
  centres: Centre[];
  stockByLocation?: Record<string, number>;
  highlightOrganisationId?: string;
  highlightHubId?: string;
  highlightLocationName?: string;
}) {
  const points = centres.filter(
    (c) =>
      typeof c.latitude === 'number' &&
      typeof c.longitude === 'number' &&
      (c.latitude !== 0 || c.longitude !== 0),
  );

  if (points.length === 0) {
    return (
      <p className="text-sm text-gray-500 py-6 text-center">
        No centre coordinates yet — restart backend to seed Kashmir collection points.
      </p>
    );
  }

  const mine = points.find((c) =>
    isMyCentre(c, highlightOrganisationId, highlightHubId, highlightLocationName),
  );
  const centerLat = mine?.latitude ?? points.reduce((s, p) => s + (p.latitude || 0), 0) / points.length;
  const centerLng =
    mine?.longitude ?? points.reduce((s, p) => s + (p.longitude || 0), 0) / points.length;

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap gap-3 text-xs text-gray-400 px-0.5">
        <span className="inline-flex items-center gap-1.5">
          <span className="inline-block w-2.5 h-2.5 rounded-full bg-red-500" /> Your centre
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="inline-block w-2.5 h-2.5 rounded-full bg-blue-500" /> Other hubs
        </span>
      </div>
      <div className="h-64 md:h-80 rounded-xl overflow-hidden border border-gray-700">
        <MapContainer
          center={[centerLat!, centerLng!]}
          zoom={mine ? 9 : 8}
          className="h-full w-full"
          scrollWheelZoom={false}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {points.map((c) => {
            const loc = c.location_name || c.name;
            const stock = stockByLocation?.[loc] ?? stockByLocation?.[c.name];
            const mineHere = isMyCentre(
              c,
              highlightOrganisationId,
              highlightHubId,
              highlightLocationName,
            );
            return (
              <Marker
                key={c.organisation_id}
                position={[c.latitude!, c.longitude!]}
                icon={mineHere ? redIcon : blueIcon}
                zIndexOffset={mineHere ? 1000 : 0}
              >
                <Popup>
                  <div className="text-sm">
                    {mineHere && (
                      <p className="text-red-600 font-semibold text-xs mb-1">Your centre</p>
                    )}
                    <p className="font-semibold">{c.name}</p>
                    <p className="text-gray-600">{c.location_name}</p>
                    {typeof stock === 'number' && (
                      <p className="mt-1">
                        Available stock: <strong>{stock}</strong>
                      </p>
                    )}
                  </div>
                </Popup>
              </Marker>
            );
          })}
        </MapContainer>
      </div>
    </div>
  );
}
