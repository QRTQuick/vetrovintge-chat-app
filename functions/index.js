const functions = require('firebase-functions');
const admin = require('firebase-admin');

admin.initializeApp();

/**
 * Cloud Function to send push notifications when a new message is sent
 * Triggers on every write to chats/{chatId}/messages/{messageId}
 */
exports.notifyNewMessage = functions
  .region('us-central1')
  .firestore.document('chats/{chatId}/messages/{messageId}')
  .onCreate(async (snap, context) => {
    const message = snap.data();
    const { chatId, receiverId, content, senderId } = message;

    // Get receiver's FCM token
    const receiverDoc = await admin.firestore().collection('users').doc(receiverId).get();
    const senderDoc = await admin.firestore().collection('users').doc(senderId).get();

    const receiverFcmToken = receiverDoc.data()?.fcmToken;
    const senderName = senderDoc.data()?.name || 'Someone';

    if (!receiverFcmToken) {
      console.log('No FCM token for receiver:', receiverId);
      return;
    }

    // Prepare notification payload
    const payload = {
      notification: {
        title: senderName,
        body: content.substring(0, 100),
        clickAction: 'FLUTTER_NOTIFICATION_CLICK',
      },
      data: {
        chatId,
        senderId,
        messageType: 'chat',
      },
    };

    try {
      await admin.messaging().sendToDevice(receiverFcmToken, payload);
      console.log('Notification sent to:', receiverId);
    } catch (error) {
      console.error('Error sending notification:', error);
    }
  });

/**
 * Cloud Function to update message status when read
 * Called from client to mark messages as read
 */
exports.updateMessageStatus = functions
  .region('us-central1')
  .https.onCall(async (data, context) => {
    // Check authentication
    if (!context.auth) {
      throw new functions.https.HttpsError(
        'unauthenticated',
        'User must be authenticated'
      );
    }

    const { chatId, messageIds, status } = data;
    const userId = context.auth.uid;

    try {
      const batch = admin.firestore().batch();

      for (const messageId of messageIds) {
        const docRef = admin
          .firestore()
          .collection('chats')
          .doc(chatId)
          .collection('messages')
          .doc(messageId);

        batch.update(docRef, { status });
      }

      await batch.commit();
      return { success: true };
    } catch (error) {
      console.error('Error updating message status:', error);
      throw new functions.https.HttpsError('internal', error.message);
    }
  });

/**
 * Cloud Function to handle user presence heartbeat
 * Called periodically to update lastSeen timestamp
 */
exports.updateUserPresence = functions
  .region('us-central1')
  .https.onCall(async (data, context) => {
    if (!context.auth) {
      throw new functions.https.HttpsError(
        'unauthenticated',
        'User must be authenticated'
      );
    }

    const userId = context.auth.uid;
    const { isOnline } = data;

    try {
      await admin.firestore().collection('users').doc(userId).update({
        isOnline,
        lastSeen: admin.firestore.FieldValue.serverTimestamp(),
      });

      return { success: true };
    } catch (error) {
      console.error('Error updating presence:', error);
      throw new functions.https.HttpsError('internal', error.message);
    }
  });
