#include <QtCore/QTimer>
#include <QtGui/QBackingStore>
#include <QtGui/QGuiApplication>
#include <QtGui/QPainter>
#include <QtGui/QWindow>

#include <cstdio>

class ProbeWindow final : public QWindow
{
public:
    ProbeWindow() : backingStore(this)
    {
        resize(160, 96);
        setTitle(QStringLiteral("RootWeave Qt Wayland probe"));
    }

protected:
    void exposeEvent(QExposeEvent *) override
    {
        if (!isExposed() || submitted)
            return;

        backingStore.resize(size());
        const QRect pixels(QPoint(), size());
        backingStore.beginPaint(pixels);
        {
            QPainter painter(backingStore.paintDevice());
            painter.fillRect(pixels, QColor(35, 91, 126));
        }
        backingStore.endPaint();
        backingStore.flush(pixels);
        submitted = true;

        // Keep the connection alive while the compositor maps the surface.
        QTimer::singleShot(1000, this, [] {
            std::puts("Qt Wayland raster buffer submitted");
            QCoreApplication::exit(0);
        });
    }

private:
    QBackingStore backingStore;
    bool submitted = false;
};

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (QGuiApplication::platformName() != QStringLiteral("wayland"))
        return 2;

    std::printf("Qt %s platform %s\n", qVersion(),
                qPrintable(QGuiApplication::platformName()));
    ProbeWindow window;
    QTimer::singleShot(10000, &app, [] { QCoreApplication::exit(3); });
    window.show();
    return app.exec();
}
