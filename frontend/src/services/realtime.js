import Pusher from 'pusher-js';
import api from './api';

let client;
export function getPusher() {
  const key = import.meta.env.VITE_PUSHER_KEY;
  if (!key) return null;
  if (!client) client = new Pusher(key, {
    cluster: import.meta.env.VITE_PUSHER_CLUSTER || 'mt1',
    authorizer: (channel) => ({
      authorize: (socketId, callback) => {
        api.post('/pusher/auth/', { socket_id: socketId, channel_name: channel.name })
          .then(({ data }) => callback(null, data))
          .catch((error) => callback(error, error.response?.data));
      },
    }),
  });
  return client;
}
